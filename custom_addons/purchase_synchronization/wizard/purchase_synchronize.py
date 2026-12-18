# -*- coding: utf-8 -*-

import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
reload(sys)
sys.setdefaultencoding("utf-8")

class purchase_synchronize(models.TransientModel):
    _name = "purchase.synchronize"

    # target_server_id = fields.Many2one('purchase.synchronization.target.server', 'Target Server', required=True)
    @api.multi
    def _get_count_list(self):
        #data_obj = self.env['stock.move']
        stock_picking_source = self.env['stock.picking'].browse(self._context.get('active_id'))

        for data in self:
            #list_data = data_obj.search([(stock_picking_source.move_lines)])
            list_data = stock_picking_source.move_lines
            data.stock_move_count = len(list_data)

    stock_move_count = fields.Integer("Count", compute='_get_count_list')

    @api.multi
    def purchase_synchronize(self):
        stock_picking = self.env['stock.picking'].browse(self._context.get('active_id'))
        target_servers = self.env['purchase.synchronization.target.server'].search_read([('partner_id','=',stock_picking.partner_id.id)])
        if not target_servers:
            raise osv.except_osv(_('Target server not found!'),_('Target server not configured for partner %s.' % (stock_picking.partner_id.name)))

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
            raise Warning( _("Unable to Connect to Database. 'Error: %s'") % e)

        stock_picking_source = self.env['stock.picking'].browse(self._context.get('active_id'))
        partner_source = self.env['res.partner'].browse(int(stock_picking_source.company_id.partner_id))

        try:
            partners = target_connection.execute_kw(db_target, uid_target, password_target, 'res.partner', 'search_read',
                                                    [[['customs_code', '=', partner_source.customs_code]]],
                                                    {'fields': ['property_product_pricelist_purchase','company_id'], 'limit': 1})
        except Exception, e:
            raise Warning( _("Unable to search the partner. 'Error: %s'") % e)

        try:
            product_pricelists = target_connection.execute_kw(db_target, uid_target, password_target,
                                                              'product.pricelist', 'search_read',
                                                              [[['id', '=', partners[0]['property_product_pricelist_purchase'][0]]]],
                                                              {'fields': ['currency_id'], 'limit': 1} )
        except Exception, e:
            raise Warning( _("Unable to search the pricelist. 'Error: %s'") % e)

        try:
            stock_picking_types = target_connection.execute_kw(db_target, uid_target, password_target, 'stock.picking.type', 'search_read', [[['code', '=', 'incoming'], ['warehouse_id.company_id', '=', partners[0]['company_id'][0]]]], {'fields': ['default_location_dest_id'], 'limit': 1})
        except Exception, e:
            raise Warning( _("Unable to search the stock picking type. 'Error: %s'") % e)

        purchase_orders = target_connection.execute_kw(db_target, uid_target, password_target, 'purchase.order', 'search', [[['partner_ref', '=', stock_picking_source.name], ['partner_id', '=', partners[0]['id']]]])
        if purchase_orders:
            raise osv.except_osv(_('Error!'),_('%s is already synchronized with %s.' % (stock_picking_source.name, target_servers[0]['name'])))

        stock_moves = self.env['stock.move'].search_read([('picking_id', '=', self._context.get('active_id'))], ['product_id', 'product_uom'])

        products_not_found = ""
        product_uoms_not_found = ""
        for stock_move in stock_moves:
            product_source = self.env['product.product'].browse(stock_move['product_id'][0])
            product_uom_source = self.env['product.uom'].browse(stock_move['product_uom'][0])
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
            purchase_line_list=[]
            for stock_move in stock_picking_source.move_lines:
                if stock_move.state != 'cancel':

                    products = target_connection.execute_kw(db_target, uid_target, password_target, 'product.product',
                                                            'search_read',
                                                            [[['default_code', '=', stock_move.product_id.default_code]]],
                                                            {'fields': ['name_template'], 'limit': 1})
                    product_uoms = target_connection.execute_kw(db_target, uid_target, password_target, 'product.uom',
                                                                'search_read',
                                                                [[['name', '=', stock_move.product_uom.name]]],
                                                                {'fields': ['name'], 'limit': 1, 'context': {'lang': 'fr_FR'}})
                    purchase_line_id ={
                       # 'order_id': purchase_order_id,
                        'product_id': products[0]['id'],
                        'name': products[0]['name_template'],
                        'product_uom': product_uoms[0]['id'],
                        'partner_id': partners[0]['id'],
                        'company_id': partners[0]['company_id'][0],
                        'price_unit': stock_move.price,
                        'discount': stock_move.discount,
                        'product_qty': stock_move.product_qty,
                        'date_planned': stock_picking_source.date_done,
                        'state': 'draft',
                    }
                    purchase_line_id=(0,0,purchase_line_id)
                    purchase_line_list.append(purchase_line_id)

            # initialisation purchase_order_id
            purchase_id = {
                'partner_id': partners[0]['id'],
                'company_id': partners[0]['company_id'][0],
                'pricelist_id': product_pricelists[0]['id'],
                'currency_id': product_pricelists[0]['currency_id'][0],
                'invoice_method': 'picking',
                'picking_type_id': stock_picking_types[0]['id'],
                'location_id': stock_picking_types[0]['default_location_dest_id'][0],
                'partner_ref': stock_picking_source.name,
                'origin': stock_picking_source.name,
            }
            purchase_id.update({'order_line': (purchase_line_list)})
            purchase_order_id = target_connection.execute_kw(db_target, uid_target, password_target, 'purchase.order','create', [purchase_id])

            purchase_order_id = target_connection.execute_kw(db_target, uid_target, password_target, 'purchase.order',
                                                             'write',
                                                             [[purchase_order_id], {
                                                                 'date_order': datetime.datetime.now().strftime(
                                                                     "%Y-%m-%d %H:%M")}])



        except Exception, e:
            raise Warning( _("Unable to create purchase order. 'Error: %s'") % e)