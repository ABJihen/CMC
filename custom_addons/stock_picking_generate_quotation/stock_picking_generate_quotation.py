# -*- coding: utf-8 -*-

import datetime
import time
import openerp
from openerp import models, fields, api, _
from operator import attrgetter
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import xmlrpclib
import ssl
import base64
from openerp.http import request

class sale_order_line(models.Model):
    _inherit = "sale.order.line"

    reliquat_stk_mv_id = fields.Many2one('stock.move', string="Reliquat stock move")


class sale_order(models.Model):
    _inherit = "sale.order"

    reason_of_lost = fields.Selection(selection=[('price', 'Price'),('delivery_time', 'Delivery time'),('other', 'Other')], track_visibility='onchange')
    request_description = fields.Text('Description', track_visibility='onchange')
    delivery_time = fields.Date('Delivery time')

    @api.one
    def action_generate_crm_opportunity(self):

        target_servers = self.env['purchase.synchronization.target.server'].search_read([('name','=','CRM')])
        if not target_servers:
            raise osv.except_osv(_('Target server not found!'),_('Target server not configured.'))

        if not self.delivery_time:
            raise osv.except_osv(_('Delivery time required!'),_('You must add the delivery time!'))

        self.write({'note':str(self.note)+_("Delivery time: ")+str(self.delivery_time)})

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

        # get partner in CRM
        try:
            crm_partners = target_connection.execute_kw(db_target, uid_target, password_target, 'res.partner', 'search_read', [[['customs_code', '=', self.partner_id.customs_code]]], {'fields': ['property_product_pricelist_purchase','company_id'], 'limit': 1})
        except Exception, e:
            raise Warning( _("Unable to search the partner. 'Error: %s'") % e)

        if crm_partners:
            #get salesman for this quotation
            users=[]
            usr_ids=[]
            for line in self.order_line:
                try:
                    usr_rel= self.env['partner.categ.rel'].search([('partner_id','=',self.partner_id.id),('categ_id','=',line.product_id.classe.id)])
                    salesman_id=self.env['partner.categ.rel'].browse(usr_rel.id)
                    if salesman_id.salesman_id.id not in usr_ids:
                        usr_ids.append(salesman_id.salesman_id.id)
                        users.append(salesman_id.salesman_id.email)
                except Exception, e:
                    raise Warning( _("No salesman defined fo this partner. 'Error: %s'") % e)

            for user in users:
                # get salesman in CRM
                mail_chef=''
                try:
                    crm_salesman = target_connection.execute_kw(db_target, uid_target, password_target, 'res.partner', 'search_read', [[['email', '=', user]]], {'fields': ['user_ids','section_id','email'], 'limit': 1})
                except Exception, e:
                    raise Warning( _("Unable to search the salesman. 'Error: %s'") % e)


                # try:
                #     crm_salesman_chef = target_connection.execute_kw(db_target, uid_target, password_target, 'crm.case.section', 'search_read', [[['id', '=', crm_salesman[0]['section_id'][0]]]], {'fields': ['user_id'], 'limit': 1})
                #     crm_chef = target_connection.execute_kw(db_target, uid_target, password_target, 'res.users', 'search_read', [[['id', '=', crm_salesman_chef[0]['id']]]], {'fields': ['login'], 'limit': 1})
                #     if crm_chef:
                #         mail_chef=crm_chef[0]['login']
                # except Exception, e:
                #     raise Warning( _("Unable to search the chef. 'Error: %s'") % e)

                crm_opportunity_exist = target_connection.execute_kw(db_target, uid_target, password_target, 'crm.lead', 'search_read', [[['src_quotation_id', '=', self.id]]], {'fields': ['user_id','name'], 'limit': 1})
                if crm_opportunity_exist:
                    raise Warning( _("Opportunity exist."))

                #create opportunity in CRM
                #try:
                if self.client_order_ref == '%Instance%':
                    object =  _('Quotation for reliquat')
                else:
                    object = _('Quotation for prospect')
                crm_opportunity = target_connection.execute_kw(db_target, uid_target, password_target, 'crm.lead', 'create', [{
                    'partner_id': crm_partners[0]['id'],
                    'company_id': crm_partners[0]['company_id'][0],
                    'type':'opportunity',
                    'user_id':crm_salesman[0]['user_ids'][0],
                    'name': object + ' N°: ' + str(self.name),
                    'src_db_name':request.db,
                    'src_quotation_id':self.id,
                    'src_email_answer':self.user_id.partner_id.email,
                    'section_id':crm_salesman[0]['section_id'][0],
                    'probability':50,
                    'priority':'4'
                }])
                if crm_opportunity:
                    ir_actions_report = self.env['ir.actions.report.xml']
                    report = ir_actions_report.search([('name', '=', 'Devis Mail')])
                    report_service = 'report.' + report.report_name
                    data, format = openerp.report.render_report(self.env.cr,self.env.uid, [self.id], report.report_name, {},{'lang': 'fr_FR'})
                    if not report.attachment:
                        result = base64.b64encode(data)
                        file_name = _("Quatation " + self.name+ ".pdf")
                        attachment_id = target_connection.execute_kw(db_target, uid_target, password_target, 'ir.attachment', 'create', [ {
                                                                    'name': file_name,
                                                                    'db_datas': result,
                                                                    'datas_fname': file_name,
                                                                    'res_model':'crm.lead',
                                                                    'res_id':crm_opportunity,
                                                                    'type':'binary'
                                                                }])
                    #send mail for the salesmen
                    ir_mail_server = self.env['ir.mail_server']
                    message=_("An oportunity is created for you in the CRM for this quotation" + self.partner_id.name)
                    msg = ir_mail_server.build_email(self.user_id.partner_id.email, [str(crm_salesman[0]['email'])+';'+str(self.user_id.partner_id.email)+';'+str(mail_chef)], _("Opportunity for quotation:  ")+self.name, message,[],None,False,[(file_name,data)])
                    #msg = ir_mail_server.build_email('nessrine.hlaiem@cmctunisia.com', ['nessrine.hlaiem@christineconfection.com;nessrine.hlaiem@cmctunisia.com'], _("Opportunity for quotation:  ")+self.name, message)
                    ir_mail_server.send_email(msg)

                #except Exception, e:
                #    raise Warning( _("Unable to create crm lead. 'Error: %s'") % e)
        else:
            raise Warning(_("Partner %s can not be found in the CRM. (Customs code: %s)") % (self.partner_id.name, self.partner_id.customs_code))

        return True

class stock_picking(models.Model):
    _inherit = "stock.picking"

    @api.multi
    def action_generate_quotation(self):
        warehouses = self.env['stock.warehouse'].search([('company_id', '=', self.company_id.id)])
        if not warehouses.ids:
            raise osv.except_osv(_('Invalid action'), _('You cannot create quotation because you not have a warehouse.'))
        test=False
        for mv in self.move_lines:
            line_order= self.env['sale.order.line'].search([('reliquat_stk_mv_id','=',mv.id)])
            if not line_order:
                test=True
        if test==True:
            try:
                    sale_order_id = self.env['sale.order'].create({
                        'partner_id': self.partner_id.id,
                        'company_id': self.company_id.id,
                        'date_order': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                        'client_order_ref': self.name,
                        'warehouse_id': warehouses[0].id,
                        'pricelist_id': self.partner_id.property_product_pricelist.id,
                        'picking_policy': 'direct',
                        'order_policy': 'picking',
                        'state': 'draft',
                    })

                    for line in sorted(self.move_lines, key=attrgetter('id')):
                        if line.state!='cancel':
                            line_order= self.env['sale.order.line'].search([('reliquat_stk_mv_id','=',line.id)])
                            if not line_order:
                                self.env['sale.order.line'].create({
                                    'order_id': sale_order_id.id,
                                    'company_id': self.company_id.id,
                                    'order_partner_id': self.partner_id.id,
                                    'name': line.name,
                                    'product_id': line.product_id.id,
                                    'reliquat_stk_mv_id': line.id,
                                    'product_uom_qty': line.product_uos_qty,
                                    'product_uom': line.product_uos.id,
                                    'delay': line.product_id.sale_delay,
                                    'state': 'draft',
                                })

                    return {
                        'view_type': 'form',
                        'view_mode': 'form',
                        'res_model': 'sale.order',
                        'target': 'current',
                        'res_id': sale_order_id.id,
                        'type': 'ir.actions.act_window'
                    }
            except Exception, e:
                raise Warning( _("Unable to create quotation. 'Error: %s'") % e)
        else:
            raise osv.except_osv(_('Error!'),_('There is an existing quotation for this instance.'))

class stock_move(models.Model):
    _inherit = "stock.move"

    @api.one
    def _get_instance_processing_state(self):
        if self.picking_id.state=='cancel':
            self.instance_processing_state = _("cancel")
        elif self.state=='cancel':
            self.instance_processing_state = _("cancel")
        elif self.picking_id.state=='done':
            self.instance_processing_state = _("done")
        else:
            line_order= self.env['sale.order.line'].search([('reliquat_stk_mv_id','=',self.id)], limit=1, order='id desc')
            sale_orders = line_order.order_id
            if sale_orders:
                self.instance_processing_state = _("confirmed") if sale_orders[0].state == 'confirmed' else _("processed")
            else:
                line_order= self.env['sale.order.line'].search([('order_id.partner_id','=',self.picking_id.partner_id.id),('product_id','=',self.product_id.id),('order_id.client_order_ref', '=', self.picking_id.name)], limit=1, order='id desc')
                sale_orders = line_order.order_id
                if sale_orders:
                    self.instance_processing_state = _("confirmed") if sale_orders[0].state == 'confirmed' else _("processed")
                else:
                    self.instance_processing_state = _("untreated")
        if self.force_treated == True:
            self.instance_processing_state = _("confirmed")

    @api.one
    def _get_quotation_delivery_time(self):
        line_order= self.env['sale.order.line'].search([('reliquat_stk_mv_id','=',self.id)], limit=1, order='id desc')
        if line_order:
            sale_orders = line_order.order_id
            self.quotation_delivery_time = sale_orders[0].delivery_time
        else:
            self.quotation_delivery_time = False

    instance_processing_state = fields.Char(string='Instance Processing State', compute="_get_instance_processing_state", readonly=True)
    quotation_delivery_time = fields.Char(string='Quotation delivery time', compute="_get_quotation_delivery_time", readonly=True)
