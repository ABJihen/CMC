# -*- coding: utf-8 -*-

import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys

import logging
_logger = logging.getLogger(__name__)

reload(sys)
sys.setdefaultencoding("utf-8")


class purchase_synchro(models.TransientModel):
    _name = "purchase.synchro"



    @api.multi
    def purchase_synchro(self):
        purchase_order = self.env['purchase.order'].browse(self._context.get('active_id'))
        target_servers = self.env['purchase.synchronization.target.server'].search_read([('partner_id','=',purchase_order.partner_id.id)])
        if not target_servers:
            raise osv.except_osv(_('Target server not found!'),_('Target server not configured for partner %s.' % (purchase_order.partner_id.name)))

        host_target = target_servers[0]['host']
        port_target = int(target_servers[0]['port'])
        db_target = target_servers[0]['db_name']
        username_target = target_servers[0]['user']
        password_target = target_servers[0]['password']

        try:
            if(port_target):
                url1_target = '%s:%d/xmlrpc/2/common'%(host_target,port_target)
                url2_target = '%s:%d/xmlrpc/2/object'%(host_target,port_target)
            else:
                url1_target = '%s/xmlrpc/2/common'%(host_target)
                url2_target = '%s/xmlrpc/2/object'%(host_target)
            if('https' in host_target):
                ssl.PROTOCOL_SSLv23 = ssl.PROTOCOL_TLSv1
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
            else:
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False)
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False)

        except Exception, e:
            raise Warning( _("Unable to Connect to Database."))

        purchase_order_source = self.env['purchase.order'].browse(self._context.get('active_id'))
        partner_source = self.env['res.partner'].browse(int(purchase_order_source.company_id.partner_id))

        try:
            partners = target_connection.execute_kw(db_target, uid_target, password_target, 'res.partner', 'search_read',
                                                    [[['customs_code', '=', partner_source.customs_code]]],
                                                    {'fields': ['property_product_pricelist','company_id'], 'limit': 1})
        except Exception, e:
            raise Warning( _("Unable to search the partner."))

        try:
            product_pricelists = target_connection.execute_kw(db_target, uid_target, password_target,
                                                              'product.pricelist', 'search_read',
                                                              [[['id', '=', partners[0]['property_product_pricelist'][0]]]],
                                                              {'fields': ['currency_id'], 'limit': 1} )
        except Exception, e:
            raise Warning( _("Unable to search the pricelist."))

        sale_orders = target_connection.execute_kw(db_target, uid_target, password_target, 'sale.order', 'search', [[['client_order_ref', '=', purchase_order_source.name], ['partner_id', '=', partners[0]['id']]]])
        if sale_orders:
            raise osv.except_osv(_('Error!'),_('%s is already synchronized with %s.' % (purchase_order_source.name, target_servers[0]['name'])))

        purchase_lines = self.env['purchase.order.line'].search_read([('order_id', '=', self._context.get('active_id'))], ['product_id', 'product_uom'])

        products_not_found = ""
        product_uoms_not_found = ""
        for purchase_line in purchase_lines:
            product_source = self.env['product.product'].browse(purchase_line['product_id'][0])
            product_uom_source = self.env['product.uom'].browse(purchase_line['product_uom'][0])
            product_results = target_connection.execute_kw(db_target, uid_target, password_target, 'product.product', 'search', [[['default_code', '=', product_source.default_code]]])
            product_uom_results = target_connection.execute_kw(db_target, uid_target, password_target, 'product.uom', 'search', [[['name', '=', product_uom_source.name]]], {'context': {'lang': 'fr_FR'}})
            if not product_results:
                products_not_found = products_not_found+"["+product_source.default_code+"] "+product_source.name+"\n"
            if not product_uom_results:
                product_uoms_not_found = product_uoms_not_found+product_uom_source.name+"\n"

        if products_not_found != "":
            raise osv.except_osv(_('Products not found!'),_(products_not_found))
        if product_uoms_not_found != "":
            raise osv.except_osv(_('Units of measure not found!'),_(product_uoms_not_found))

        try:
            # purchase_order_line
            sale_line_list=[]
            for purchase_line in purchase_order_source.order_line:
                if purchase_line.state != 'cancel':

                    products = target_connection.execute_kw(db_target, uid_target, password_target, 'product.product',
                                                            'search_read',
                                                            [[['default_code', '=', purchase_line.product_id.default_code]]],
                                                            {'fields': ['name_template'], 'limit': 1})
                    _logger.info('products %s', products)
                    product_uoms = target_connection.execute_kw(db_target, uid_target, password_target, 'product.uom',
                                                                'search_read',
                                                                [[['name', '=', purchase_line.product_uom.name]]],
                                                                {'fields': ['name'], 'limit': 1, 'context': {'lang': 'fr_FR'}})
                    
                    sale_line_id ={
                        'product_id': products[0]['id'],
                        'name': products[0]['name_template'],
                        'product_uom': product_uoms[0]['id'],
                        'product_uom_qty': purchase_line.product_qty,
                        'order_partner_id': partners[0]['id'],
                        'company_id': partners[0]['company_id'][0],
                        'state': 'draft',
                    }
                    _logger.info('sale_line_id %s', sale_line_id)
                    sale_line_id=(0,0,sale_line_id)
                    sale_line_list.append(sale_line_id)
                    _logger.info('sale_line_list %s', sale_line_list)

            # initialisation purchase_order_id
            sale_id = {
                'partner_id': partners[0]['id'],
                'company_id': partners[0]['company_id'][0],
                'pricelist_id': product_pricelists[0]['id'],
                'pricelist_id_copy': product_pricelists[0]['id'],
                'currency_id': product_pricelists[0]['currency_id'][0],
                'date_order': purchase_order_source.date_order,
                'client_order_ref': purchase_order_source.name,
            }
            sale_id.update({'order_line': (sale_line_list)})
            sale_order_id = target_connection.execute_kw(db_target, uid_target, password_target, 'sale.order','create', [sale_id])

            sale_order_id = target_connection.execute_kw(db_target, uid_target, password_target, 'sale.order',
                                                             'write',
                                                             [[sale_order_id], {
                                                                 'date_order': datetime.datetime.now().strftime(
                                                                     "%Y-%m-%d %H:%M")}])
            sale_orders = target_connection.execute_kw(db_target, uid_target, password_target, 'sale.order', 'search_read',
                                                    [[['client_order_ref', '=', purchase_order_source.name], ['partner_id', '=', partners[0]['id']]]],
                                                    {'fields': ['name','order_line'], 'limit': 1})
            _logger.info('sale_order_id %s', sale_orders)
            if sale_orders:
                for sale_order in sale_orders:
                    _logger.info('sale_order_id')
                    _logger.info('sale_order_id %s', sale_order['name'])
                    _logger.info('sale_order_id %s', purchase_order_source.name)
                    _logger.info('sale_order_id %s', len(sale_order['order_line']))
                    _logger.info('1')
                    purchase=self.env['purchase.order'].search([('id', '=', self._context.get('active_id'))])
                    _logger.info('purchase %s', purchase)
                    _logger.info('3')
                    purchase.send_by_mail(sale_order['name'], len(sale_order['order_line']))
                    

            

        except Exception, e:
            raise Warning( _("Unable to create sale order."))
        
        
        
class purchase_order(models.Model):
    _name = "purchase.order"
    _inherit = ["purchase.order","mail.thread"]
    
    
    mark_so_as_sent=fields.Boolean(String="sent", default=False, track_visibility='onchange')
    
    def send_by_mail(self, order, lines):
        parameter_obj = self.env['ir.config_parameter']
        param_email_to = parameter_obj.get_param('purchase_synchro_alert_email_to')  
        param_email_cc = parameter_obj.get_param('purchase_synchro_alert_email_cc')       
        send_email = self.env.ref('purchase_synchro_cmc.purchase_order_mail_template')
        _logger.info('3')
        company_id = self.env['res.company']._company_default_get()
        _logger.info('company_id %s', company_id)
        if company_id:
            company = self.env['res.company'].browse(company_id)
            _logger.info('company %s', company)
            company_name = company.name
        _logger.info('4')        
        email_context = {
            'email_to': param_email_to or '',
            'email_cc': param_email_cc or '',
            'sale_name': order,
            'purchase_name': self.name,
            'products_number': lines,
            'company_name': company_name,
                        
        }

        if send_email:
            #send_email.email_to=param_email_to
            #send_email.send_mail(self.id, email_values=email_context, force_send=True)
            send_email.with_context(email_context).send_mail(self.id, force_send=True, raise_exception=True)
            self.mark_so_as_sent=True
            message = _("Commande Achat envoye par mail a: %s") % (param_email_to)
            self.message_post(body=message)
        return True
    