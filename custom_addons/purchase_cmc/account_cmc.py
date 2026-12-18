# coding=utf-8
import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from operator import attrgetter
from openerp.exceptions import except_orm, Warning, RedirectWarning


class account_invoice(models.Model):
    _inherit = "account.invoice"

    @api.one
    @api.depends('date_invoice','state')
    def _get_rate(self):
        date_ctx = {'date': fields.Date.context_today(self)}
        currency_rate = self.env['res.currency'].browse(self.currency_id.id)
        currency_rate = currency_rate._get_current_rate(self.with_context(date_ctx))
        self.rate = currency_rate[self.currency_id.id]

    @api.one
    @api.depends('procurement_charges', 'transit_charges', 'financial_charges')
    def _cal_charges(self):
        a = self.procurement_charges
        b = self.transit_charges
        c = self.financial_charges
        self.charges = a + b + c

    @api.one
    @api.depends('supplier_invoice_number')
    def _compute_orders(self):
        orders = self.env['purchase.order'].search([('origin','=',self.supplier_invoice_number),('origin', '!=', False)])        
        self.order_ids = orders
        
    transit_charges = fields.Float(string='transit charge previsionnel',
                                   related='declaration_id.transit_charges_previsionnel', readonly=True, store=False,
                                   digits=dp.get_precision('Account'))
    procurement_charges = fields.Float(string='Procurement charges', digits=dp.get_precision('Account'))
    financial_charges = fields.Float(string='Financial charges', digits=dp.get_precision('Account'))
    rate = fields.Float(string='rate', compute='_get_rate', digits=(12, 6), readonly=True, store=True)
    company_currency_id = fields.Many2one(string='company currency', related='company_id.currency_id',
                                          relation='res.currency', readonly=True, store=False)
    charges = fields.Float(string='Charges', compute='_cal_charges', digits=dp.get_precision('Account'), readonly=True,
                           store=False)
    order_ids = fields.Many2many('purchase.order', string='Order',
        compute='_compute_orders')


    @api.multi
    def invoice_validate(self):
        if self.partner_id.isForeign():
            sqlstr = """ SELECT                              
            				purchase_id            
            			    FROM
            				purchase_invoice_rel p     
            			    WHERE p.invoice_id= %s 
            		"""
            self.env.cr.execute(sqlstr, (self.id,))
            orders = self.env.cr.fetchall()
            for ord in orders :
                order = self.env['purchase.order'].browse(ord[0])
                if (order.date_notice_reception==False)or (order.date_notice_clearance==False) or (order.date_transfer_file_transit_service==False):
                    raise Warning(_("Error \n"
                               "you must fill in the following fields: \n"
                               "Date of arrival, date of transfer of the file to the transit service, date of clearance \n"
                               "in the order form "), order.name)

        return super(account_invoice, self).invoice_validate()

    def _get_picking_in(self):
        type_obj = self.env['stock.picking.type']
        company_id = self.company_id.id
        types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id.company_id', '=', company_id)])
        if not types:
            types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id', '=', False)])
            if not types:
                raise except_orm(_('Error!'), _("Make sure you have at least an incoming picking type defined"))
        return types[0]

    @api.multi
    def generate_picking(self):

        for picking in self.picking_ids:
            if picking.state != 'cancel':
                raise except_orm(_('Invalid action !'), _('You cannot generate a picking '))
        picking_id=False
        purchase_id = False
        purchase=False
        warehouse_obj = self.env['stock.warehouse']
        company_id = self.company_id.id
        ware = warehouse_obj.search([('company_id', '=', company_id)])
        if not ware.ids:
            raise except_orm(_('Invalid action !'), _('You cannot create picking because you not have a warehouse!'))
        ware_brw = ware[0]
        orders = self.env['purchase.order'].search([('name', '=', self.origin.split(','))])
        picking_type_id=self._get_picking_in

        picking_ids = False
        if len(orders.ids) > 0:
            purchase=orders[0]
            purchase_id=purchase.id
            if purchase.state in ('except_picking','except_invoice'):
                picking_ids=False
            if purchase.invoice_method =='manual':
                picking_ids=False
            else:
                picking_ids = purchase.picking_ids

            print (picking_ids)


        if not picking_ids:
            if self.type=='in_invoice':

                if(purchase):
                    picking_type_id=purchase.picking_type_id.id

                picking_id = self.env['stock.picking'].create({
                    'partner_id': self.partner_id.id,
                    'origin': self.origin,
                    'picking_type_id': picking_type_id,
                    'state': 'draft',
                    'move_type': 'direct',
                    'note': self.comment,
                    'invoice_state': 'invoiced',
                    'invoice_id': self.id,
                    'company_id': company_id,
                })                
            for line in sorted(self.invoice_line, key=attrgetter('id')):
                order_line_id = False
                if self.type in ('in_invoice') and line.product_id.type not in ('service'):
                    order_lines = self.env['purchase.order.line'].search(
                        [('order_id', '=', purchase_id), ('product_id', '=', line.product_id.id)])
                    if len(order_lines.ids) > 0:
                        order_line_id = order_lines.ids[0]

                    price_unit = line.price_unit * ((100 -line.discount)/ 100)
                    if  line.uos_id.id !=  line.product_id.uom_id.id:
                        price_unit *=  line.uos_id.factor / line.product_id.uom_id.factor
                    if line.invoice_id.currency_id.id != line.company_id.currency_id.id:
                        #we don't round the price_unit, as we may want to store the standard price with more digits than allowed by the currency
                        price_unit = line.invoice_id.currency_id.compute(price_unit, line.company_id.currency_id)
                    if(purchase):
                        location_dest_id=purchase.location_id.id
                        #procurement=order_lines[0].procurement_ids
                    else:
                        location_dest_id=ware_brw and ware_brw.lot_stock_id and ware_brw.lot_stock_id.id

                    self.env['stock.move'].create({
                        'name': line.name or '',
                        'product_id': line.product_id.id,
                        'product_uom': line.uos_id.id,
                        'product_uos': line.uos_id.id,
                        'product_uom_qty': line.quantity,
                        'product_uos_qty': line.quantity,
                        'date': self.date_invoice,
                        'location_id':  self.partner_id.property_stock_supplier.id,
                        'location_dest_id': location_dest_id,
                        'picking_id': picking_id.id,
                        'partner_id':  self.partner_id.id,
                        'move_dest_id': False,
                        'state': 'draft',
                        'purchase_line_id': order_line_id,
                        'company_id': self.company_id.id,
                        'price_unit': price_unit,
                        'picking_type_id': 1,
                        #'group_id': procurement[0].group_id.id if procurement else False,  #move group is same as group of procurements if it exists, otherwise take another group
                       # 'procurement_id': procurement[0].id if procurement else False,
                        'origin': line.invoice_id.origin,
                        'route_ids': ware_brw and [(6, 0, [x.id for x in ware_brw.route_ids])] or [],
                        'warehouse_id':ware_brw.id,
                        'invoice_state': 'invoiced',
                        'invoice_line_id': line.id,
        })

            self.write({'picking_ok': True})

        return picking_id if picking_id else False


class account_invoice_line(models.Model):
    _inherit = 'account.invoice.line'



    @api.multi
    @api.depends('price_subtotal')
    def get_charge_invoice(self):
        charge = 0.0
        for line in self.invoice_id.invoice_line:
            if (line.product_id and line.product_id.type == 'service'):
                charge = charge + line.price_subtotal
        return charge

    @api.one
    @api.depends('invoice_id.date_invoice', 'invoice_id.state', 'invoice_id.invoice_line', 'invoice_id.charges')
    def _cal_prix_revient(self):
        charge_invoice = False
        if self:
            if self.invoice_id.type == 'in_invoice':
                if not charge_invoice:
                    charge_invoice = self.get_charge_invoice()
                if self.product_id and self.product_id.type != 'service':
                    to_currency = self.invoice_id.company_id.currency_id
                    product_uom = self.uos_id.id
                    date_ctx = {'date': fields.Date.context_today(self)}
                    currency = self.invoice_id.currency_id.with_context((date_ctx))    
                    prix_converti = currency.compute(self.price_unit * (1 - (self.discount or 0.0) / 100.0), to_currency)
                    if self.product_id:
                        prix_converti = self.env['product.uom']._compute_price(product_uom, prix_converti,
                                                                               self.product_id.product_tmpl_id.uom_id.id)
                    if self.invoice_id.amount_untaxed > 0:
                        montant_a_convertir = self.invoice_id.amount_untaxed - charge_invoice
                        total_invoice_converti = currency.compute(montant_a_convertir, to_currency)
                        charge_invoice_converti = currency.compute(charge_invoice, to_currency)
                        pourcentage_frais = (self.invoice_id.charges + charge_invoice_converti) / total_invoice_converti
                        self.prix_revient_unitaire = (1 + pourcentage_frais) * prix_converti
                    else:
                        self.prix_revient_unitaire = prix_converti

    @api.one
    @api.depends('list_price', 'prix_revient_unitaire')
    def _cal_marge(self):
        if self.list_price and self.prix_revient_unitaire:
            to_currency = self.invoice_id.company_id.currency_id
            from_amount = self.list_price
            date_ctx = {'date': fields.Date.context_today(self)}
            currency = self.invoice_id.company_id.sale_price_currency_id.with_context((date_ctx))
            prix_v_converti = currency.compute(from_amount, to_currency)
            self.marge = ((prix_v_converti / self.prix_revient_unitaire) - 1) * 100
        else:
            self.marge = ''

    code_ngp = fields.Char(string='Code NGP', related='product_id.code_ngp', readonly=True)
    product_tmpl_id = fields.Many2one(string='product template id', related='product_id.product_tmpl_id',
                                      relation='product.template', readonly=True, store=False)
    list_price = fields.Float(string='PV', related='product_tmpl_id.currency_list_price',
                              digits=dp.get_precision('Account'), store=False)
    marge = fields.Float(string="Marge", compute='_cal_marge', readonly=True, store=False)
    prix_revient_unitaire = fields.Float(string="PU revient DT", compute='_cal_prix_revient',
                                         digits=dp.get_precision('Account'), readonly=True, store=True)
    stock_move_ids = fields.One2many('stock.move', 'invoice_line_id', 'Picking Line List', readonly=True)
    purchase_line_id = fields.Many2one('purchase.order.line', string='Purchase order line', readonly=False)
    
    @api.multi
    def onchange_purchase_line_id(self, purchase_line_id, origin=False, price_unit=False, quantity=False):
        """
        onchange handler of product_uom.
        """
        if purchase_line_id:
            line= self.env['purchase.order.line'].browse(purchase_line_id)
            return {'value': {'origin': line.order_id.name or '', 'price_unit':line.price_unit or 0.0, 'quantity':line.product_qty or 0.0 }}

        return {'value': {'origin': '' }}