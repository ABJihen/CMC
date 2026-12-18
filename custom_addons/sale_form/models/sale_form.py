import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
class voucher_assembly(models.Model):
    _name = "voucher.assembly"


    name = fields.Char(string='Name')
    date = fields.Date(string='Date')
    partner_id = fields.Many2one('res.partner', string='Partner')
    note = fields.Text('Note')
    state = fields.Selection(selection=[('draft', 'Draft'),('confirmed', 'Confirmed'),('cancel', 'Cancel')], default='draft', track_visibility='onchange')
    product_ids = fields.One2many('product.machine.details','voucher_assembly_id', string='Machine')


    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('voucher.assembly')
        return super(voucher_assembly, self).create(vals)

    @api.multi
    def action_confirmed(self):
        """ Changes book state to cancel.
        @return: True
        """
        self.write({'state': 'confirmed'})
        return True

    @api.multi
    def action_cancel(self):
        """ Changes book state to cancel.
        @return: True
        """
        self.write({'state': 'cancel'})
        return True

    @api.multi
    def voucher_print(self):
        return self.env['report'].get_action(self, 'sale_form.report_voucher_assembly')



class product_machine_details(models.Model):
    _name = "product.machine.details"

    product_id = fields.Many2one('product.product', string='Product')
    serial_number = fields.Char(String="Serial number")
    number = fields.Integer(string="Number")
    voucher_assembly_id = fields.Many2one('voucher.assembly', string='Voucher Assembly')
    technician = fields.Many2one('res.partner', string='Technician', states={'draft': [('readonly', False)]})
    date = fields.Date('Date')




class sale_form(models.Model):
    _name = "sale.order.line"
    _inherit = "sale.order.line"
    _order = "id DESC"




    @api.one
    @api.depends('order_id.state')
    def _get_cc_sale_price(self):
        ctx = dict(self._context, lang=self.order_id.partner_id.lang)
        company_currency = self.order_id.company_id.currency_id
        ctx['date'] = self.order_date
        self.cc_sale_price=self.order_id.currency_id.with_context(ctx).compute(self.price_unit, company_currency)

    @api.one
    def _get_cost_margin(self):
        if(self.purchase_cost_price>0):
            self.cost_margin=((self.cc_sale_price-self.purchase_cost_price)/self.purchase_cost_price)*100

    @api.one
    def _get_margin(self):
        if(self.cc_sale_price>0):
            self.margin=((self.cc_sale_price-self.purchase_cost_price)/self.cc_sale_price)*100



    order_date = fields.Datetime(related='order_id.date_order', readonly="True", store=False)
    resident = fields.Selection(related='order_partner_id.resident', readonly="True",store=False)
    insured = fields.Selection(related='order_partner_id.insured', readonly="True",store=False)
    insurance_credit_limit = fields.Float(related='order_partner_id.insurance_credit_limit', readonly="True",store=False)
    credit = fields.Float(related='order_partner_id.credit', readonly="True",store=False)
    payment_term = fields.Many2one(related='order_partner_id.property_payment_term', readonly="True",store=False)
    mrp_production_id = fields.Many2one('mrp.production',  string='Mrp production')
    special_payment_term = fields.Char('Special payment term')
    purchase_cost_price = fields.Float(string="Purchase cost price")
    last_purchase_cost_price = fields.Float(string="Purchase cost price",)
    product_cost_price = fields.Float(related='product_id.purchase_cost_price',string="Product cost price", readonly="True")
    cc_sale_price = fields.Float(string="CC sale price", compute="_get_cc_sale_price",store=True)
    cost_margin= fields.Float(compute="_get_cost_margin",string="Cost Margin", digits= dp.get_precision('Discount'), store=False)
    margin= fields.Float(compute="_get_margin",string="Margin", digits= dp.get_precision('Discount'), store=False)
    serial_number_ids = fields.One2many('machine.serial.number','sale_form_id', String="Machine serial number")
    supplier_warrenty_date = fields.Date(String="Supplier warrenty date")
    company_warrenty_date = fields.Date(String="Company warrenty date")
    salesman_order_line_id = fields.Many2one('res.partner', string="Salesman")
    voucher_assembly_id = fields.Many2one('voucher.assembly', string='Voucher Assembly')


    @api.multi
    def onchange_mrp_production_id(self, mrp_production_id=False):
        of= self.env['mrp.production'].browse(mrp_production_id)
        cost=0.0
        if of:
            bom=of[0].bom_id
            if bom:
                for line in bom.bom_line_ids:
                    cost=cost+line.purchase_cost_price
        return {'value' : {'purchase_cost_price' : cost}}

    @api.multi
    def onchange_voucher_assembly_id(self, voucher_assembly_id=False):
        vh= self.env['product.machine.details'].search([('voucher_assembly_id','=',voucher_assembly_id),('product_id','=',self.product_id.id)])
        res = {'value': {'serial_number_ids': []}}
        if vh:
            vh_as=vh[0]
            rs = {
                         'serial_number':str(vh_as.serial_number),
                    }
            res['value']['serial_number_ids'].append(rs)

        return res



    @api.multi
    @api.depends('product_id')
    def name_get(self):
        result = []
        for sale_form in self:
            name =  sale_form.product_id.default_code
            result.append((sale_form.id, name))
        return result

    @api.model
    def create(self,values):
        print(values.get('product_id'))
        if values.get('product_id'):
            defaults = {}
            defaults['last_purchase_cost_price'] = self.env['product.product'].browse( values.get('product_id')).last_purchase_price
            values = dict(defaults, **values)
        return super(sale_form, self).create(values)

    @api.multi
    def sale_form_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'sale_form.report_sale_form')



class machine_serial_number(models.Model):
    _name = "machine.serial.number"

    serial_number = fields.Char(String="Serial number")
    sale_form_id = fields.Many2one('sale.order.line', string='Sale form')


    @api.multi
    @api.depends('serial_number')
    def name_get(self):
        result = []
        for serial_number in self:
            result.append((serial_number.id,serial_number.serial_number ))
        return result
