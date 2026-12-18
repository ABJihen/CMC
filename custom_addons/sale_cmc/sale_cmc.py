# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _

import logging
_log = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time


class sale_office_order(models.Model):
    _name = "sale.office.order"
    _inherit = ["mail.thread"]
    _order = 'order_number DESC'

    @api.one
    def _assigned_to_sale_order(self):
        sale_order = self.env['sale.order'].search([('office_order_number', '=', self.id)])
        self.assigned_to_sale_order = True if sale_order else False

    order_date = fields.Date("Order date", required=True, track_visibility='onchange')
    partner_id = fields.Many2one('res.partner', required=True, string='Partner', track_visibility='onchange')
    order_number = fields.Char(string="Order num",  track_visibility='onchange')
    product_number = fields.Char(string="Product count", required=True, track_visibility='onchange')
    assigned_to_sale_order = fields.Boolean(string="Assigned to sale order", compute='_assigned_to_sale_order',search='_search_assigned_to_sale_order')

    @api.model
    def _search_assigned_to_sale_order(self, operator, operand):
        recs = self.search([]).filtered( lambda d: d.assigned_to_sale_order is True )
        if operator == '=' and operand:
            return [('id', 'in', recs.mapped('id'))]
        return [('id', 'not in', recs.mapped('id'))]


    @api.model
    def create(self, vals):
        vals['order_number'] = self.env['ir.sequence'].get('seq.sale.office')
        return super(sale_office_order, self).create(vals)

    @api.multi
    def name_get(self):
        result = []
        for sale_office in self:
            name = sale_office.order_number
            result.append((sale_office.id, name))
        return result


class sale_order(models.Model):
    _inherit = "sale.order"

    
    #old api
    def onchange_pricelist_id(self, cr, uid, ids, pricelist_id, order_lines, context=None):
        context = context or {}
        if not pricelist_id:
            return {}
        value = {
            'currency_id': self.pool.get('product.pricelist').browse(cr, uid, pricelist_id, context=context).currency_id.id,
            'pricelist_id_copy': pricelist_id
        }
        if not order_lines or order_lines == [(6, 0, [])]:
            return {'value': value}
        warning = {
            'title': _('Pricelist Warning!'),
            'message' : _('If you change the pricelist of this order (and eventually the currency), prices of existing order lines will not be updated.')
        }
        return {'warning': warning, 'value': value}
              
    @api.one
#    @api.depends('partner_id', 'order_line.product_id')
    def _get_salesman_id(self):
        result = False
        order_lines = self.order_line.filtered(lambda p: p.product_id.classe)        
        if order_lines:
            classe = order_lines[0].product_id.classe
            partner_categ_rel = self.partner_id.categ_rel_ids.filtered(lambda c: c.categ_id.id == classe.id)
            if partner_categ_rel:
                result = partner_categ_rel.salesman_id.id
        self.salesman_id = result

    pricelist_id_copy = fields.Many2one(related='pricelist_id', readonly=True ,store=False, string='Liste de prix')
    office_order_number = fields.Many2one("sale.office.order", string="Order num")
    order_number = fields.Char(string="Order num")
    contact = fields.Many2one('res.partner', string='Contact')
    autoriser = fields.Boolean('allow margin',track_visibility='onchange')
#    salesman_id = fields.Many2one('res.partner', 'Salesman', compute='_get_salesman_id', store=True, readonly=True)
    salesman_id = fields.Many2one('res.partner', 'Salesman', compute='_get_salesman_id', store=False, readonly=True)
    state = fields.Selection([
            ('draft', 'Draft Quotation'),
            ('sent', 'Quotation Sent'),
            ('cancel', 'Cancelled'),
            ('confirmed','Confirmed'),
            ('waiting_date', 'Waiting Schedule'),
            ('progress', 'Sales Order'),
            ('manual', 'Sale to Invoice'),
            ('shipping_except', 'Shipping Exception'),
            ('invoice_except', 'Invoice Exception'),
            ('done', 'Done'),
            ], 'Status', readonly=True,help="Gives the status of the quotation or sales order.\
              \nThe exception status is automatically set when a cancel operation occurs \
              in the invoice validation (Invoice Exception) or in the picking list process (Shipping Exception).\nThe 'Waiting Schedule' status is set when the invoice is confirmed\
               but waiting for the scheduler to run on the order date.", select=True)

    nbr_alert_instance = fields.Integer('Nbr alerte', default = 0)
    
    #old api
    def action_button_autoriser(self, cr, uid, ids, context=None):
        message=""
        sale_order=self.pool.get('sale.order').browse(cr, uid, ids[0])
        if sale_order:
            self.write(cr, uid, ids, {'autoriser': 'True'})
        if sale_order.partner_id.customer == False:
            raise except_orm(_('Warning!'),_('This partner is not a customer'))     
        assert len(ids) == 1, 'This option should only be used for a single id at a time.'
        self.signal_workflow(cr, uid, ids, 'order_confirm')
        return True        
        
      
    
    #old api
    def action_button_validate(self, cr, uid, ids, context=None):
        assert len(ids) == 1, 'This option should only be used for a single id at a time.'
        wf_service = netsvc.LocalService('workflow')
        wf_service.trg_validate(uid, 'sale.order', ids[0], 'order_validate', cr)

        # redisplay the record as a sales order
        view_ref = self.pool.get('ir.model.data').get_object_reference(cr, uid, 'sale', 'view_order_form')
        view_id = view_ref and view_ref[1] or False,
        return {
            'type': 'ir.actions.act_window',
            'name': _('Sales Order'),
            'res_model': 'sale.order',
            'res_id': ids[0],
            'view_type': 'form',
            'view_mode': 'form',
            'view_id': view_id,
            'target': 'current',
            'nodestroy': True,
            }

    #old api
    def action_button_confirm(self, cr, uid, ids, context=None):
        message_margin=""
        message_cost_price=""
        message_product=""
        msg_instance=""
        list_inst=""
        sale_order=self.pool.get('sale.order').browse(cr, uid, ids[0])

        parameter_obj = self.pool.get('ir.config_parameter')
        param_required_office_order_number = parameter_obj.get_param(cr, uid, 'required_office_order_number')
        if param_required_office_order_number == 'True' and not sale_order.office_order_number:
            raise except_orm(_('Warning!'), _('Office order number is required.'))

        if sale_order.partner_id.customer == False:
            raise except_orm(_('Warning!'),_('This partner is not a customer'))     
        for line in sale_order.order_line.sorted(key=lambda r: r.create_date):
            if not line.product_id:
                if line.price_unit >= 0.001:
                    message_product = message_product + '(The price of this item ' +line.name+ ' should not be entered); \n'
        if message_product != "":
            raise except_orm(_('Warning!'), _(message_product))

        parameter_obj = self.pool.get('ir.config_parameter')
        param_test_marge = parameter_obj.get_param(cr, uid, 'test.marge.negative')
        param_test_cost = parameter_obj.get_param(cr, uid, 'test.cost.price.zero')

        if param_test_marge =="True":
            for line in sale_order.order_line:
                sale_margin =0.0
                if line.product_id:
                    if (line.company_id):
                        company=line.company_id
                        if(company):
                            from_currency_id=company.sale_price_currency_id
                            to_currency_id=company.currency_id
                            from_amount= line.price_unit
                            date_ctx = {'date': time.strftime('%Y-%m-%d')}
                            prix_converti=from_currency_id.compute_sale_conversion(from_amount,to_currency_id)
                            if param_test_cost=="True":
                                if(line.product_id.purchase_cost_price==0):
                                    message_cost_price=message_cost_price+ '(' + line.product_id.default_code +'); \n'

                            sale_margin = prix_converti-line.product_id.purchase_cost_price
                            if sale_margin<=0 :
                                message_margin=message_margin+ '(' + line.product_id.default_code +'); \n'
                    instance= self.pool.get('stock.move').search(cr,uid,[('product_id','=',line.product_id.id),
                                                                             ('picking_id.partner_id','=',sale_order.partner_id.id),
                                                                             ('state','not in',('done','cancel')),
                                                                             ('picking_id.name','ilike','Instance'),
                                                                             ('picking_id.picking_type_code','=','outgoing')], context=context)
                    instance_obj=self.pool.get('stock.move').browse(cr,uid,instance,context)
                    for inst in instance_obj:
                        list_inst=list_inst+ '('+inst.picking_id.name+')'
                    if instance:
                        msg_instance= msg_instance + _('Product: ') + str(line.product_id.default_code)+' ' + _('exist in Instance N: ')+ list_inst

        if msg_instance!="":
            self.write(cr, uid, ids, {'nbr_alert_instance': self.pool.get('sale.order').browse(cr, uid, ids[0]).nbr_alert_instance + 1})
            cr.commit()
            if self.pool.get('sale.order').browse(cr, uid, ids[0]).nbr_alert_instance < 4 :
                title = _('Erreur Instance')
                raise exceptions.Warning(title, msg_instance)

        if sale_order.partner_id.customer == False:
            raise osv.except_osv(_('Warning!'),_('This partner is not a customer'))
        if message_cost_price == "" and message_margin =="" : 
            assert len(ids) == 1, 'This option should only be used for a single id at a time.'
            self.signal_workflow(cr, uid, ids, 'order_confirm')
            return True
        if message_cost_price != "":
            message_cost_price=_(' the purhase_cost_price is 0: ' )+ message_cost_price
            raise except_orm(_(' '), _(message_cost_price))
        elif message_margin !="":  
            message_margin=_('the marge of the product is negative: ' )+ message_margin
            raise except_orm(_(' '), _(message_margin))



       
                 
    #old api
    def print_quotation(self, cr, uid, ids, context=None):
        '''
        This function prints the sales order and mark it as sent, so that we can see more easily the next step of the workflow
        '''
        assert len(ids) == 1, 'This option should only be used for a single id at a time'
        self.signal_workflow(cr, uid, ids, 'quotation_sent')
        for order in self.browse(cr, uid, ids, context=context):
            if order.state == 'draft' or order.state == 'sent' : 
                return self.pool['report'].get_action(cr, uid, ids, 'sale.order.new', context=context)
            else :
                return self.pool['report'].get_action(cr, uid, ids, 'sale.devis', context=context)  
                
class sale_order_line(models.Model):
    _inherit = 'sale.order.line'
    
    def onchange_price_unit(self, cr, uid, ids, price_unit, context=None):
        return {'value': {'price_unit_copy': price_unit}}
        
    def onchange_discount(self, cr, uid, ids, discount, context=None):
        return {'value': {'discount_copy': discount}}  

    @api.one
    def _get_standard_price(self):
        if(self.product_id):
            self.last_purchase_price=self.product_id.last_purchase_price * (1/self.product_id.currency_id.current_sale_currency_rate)





    currency_list_price=fields.Float(related='product_id.currency_list_price', readonly=True,string='List price', store=False, digits=dp.get_precision('Product Price'))
    last_purchase_price=fields.Float(compute='_get_standard_price',readonly=True, string='Standard price', store=False, digits=dp.get_precision('Product Price'))
    price_unit_copy = fields.Float(related='price_unit', readonly=True, digits=dp.get_precision('Product Price') ,store=False, string='Price Unit')
    discount_copy = fields.Float(related='discount', readonly=True, digits= dp.get_precision('Discount'), store=False, string='Discount (%)')
    qty_available = fields.Float(related='product_id.qty_available',string='Qty Stock', readonly=True, store=False)
    date_order = fields.Datetime(related='order_id.date_order', string='Date BC', readonly=True, store=False)
    disponible = fields.Char(string='Disponible', size=32)
    order_date = fields.Datetime(related='order_id.date_order', readonly="True", store=False)
    product_id = fields.Many2one('product.product',readonly=False)
    price_unit = fields.Float(readonly=False)



    @api.multi
    def action_button_cancel(self):
        self.write({'state': 'cancel'})

    @api.multi
    # Creation d'une nouvelle commande
    def action_button_affect_product(self):
        order =  self.order_id
        if self.product_id:
            order_id = self.env['sale.order'].create({
                'client_order_ref':order.name + '-Bis',
                'partner_id': order.partner_id.id,
                'user_id': order.user_id.id,
                'pricelist_id': order.pricelist_id.id,
                'currency_id': order.currency_id.id,
                'partner_invoice_id': order.partner_invoice_id.id,
                'partner_shipping_id': order.partner_shipping_id.id,
                'payment_term': order.payment_term.id,
                'order_policy': order.order_policy,
                'fiscal_position': order.fiscal_position.id,
                'company_id': order.company_id.id,
                'office_order_number': order.office_order_number.id,

            })
            self.write({'order_id':order_id.id})
            order_id.action_button_confirm()
        return True


# class product_product(models.Model):
#     _inherit = "product.product"
#
#
#     def name_get(self, cr, user, ids, context=None):
#         if context is None:
#             context = {}
#         if isinstance(ids, (int, long)):
#             ids = [ids]
#         if not len(ids):
#             return []
#
#         def _name_get(d):
#             name = d.get('name','')
#             qty_stock_after_move = d.get('qty_stock_after_move','')
#             code = context.get('display_default_code', True) and d.get('default_code',False) or False
#             if code:
#                 name = '[%s] %s (qté= %s) ' % (code,name, qty_stock_after_move)
#             return (d['id'], name)
#
#         partner_id = context.get('partner_id', False)
#         if partner_id:
#             partner_ids = [partner_id, self.pool['res.partner'].browse(cr, user, partner_id, context=context).commercial_partner_id.id]
#         else:
#             partner_ids = []
#
#         # all user don't have access to seller and partner
#         # check access and use superuser
#         self.check_access_rights(cr, user, "read")
#         self.check_access_rule(cr, user, ids, "read", context=context)
#
#         result = []
#         for product in self.browse(cr, SUPERUSER_ID, ids, context=context):
#             stock_moves_ids = self.pool.get('stock.move').search(cr, user , [('product_id', '=',product.id)],order='id desc',limit=1)
#             if stock_moves_ids:
#                 for move in self.pool.get('stock.move').browse(cr, user, stock_moves_ids):
#                     qty_stock_after_move=move.qty_stock_after_move
#
#
#
#                     variant = ", ".join([v.name for v in product.attribute_value_ids])
#                     name = variant and "%s (%s)" % (product.name, variant) or product.name
#                     sellers = []
#                     if partner_ids:
#                         sellers = filter(lambda x: x.name.id in partner_ids, product.seller_ids)
#                     if sellers:
#                         for s in sellers:
#                             seller_variant = s.product_name and (
#                                 variant and "%s (%s)" % (s.product_name, variant) or s.product_name
#                                 ) or False
#                             mydict = {
#                                       'id': product.id,
#                                       'name': seller_variant or name ,
#                                       'default_code': s.product_code or product.default_code,
#                                       'qty_stock_after_move':qty_stock_after_move,
#                                       }
#                             result.append(_name_get(mydict))
#                     else:
#                         mydict = {
#                                   'id': product.id,
#                                   'name': name,
#                                   'default_code': product.default_code,
#                                   'qty_stock_after_move': qty_stock_after_move,
#                         }
#                         result.append(_name_get(mydict))
#         return result