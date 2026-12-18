# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning

class declaration(models.Model):
    _name = 'declaration'
    _inherit = ['mail.thread']
    _description = 'Declaration'

    name = fields.Char('Number', size=64, required=True)
    type = fields.Selection([
         ('se', "SE"),
         ('sa', "SA"),
         ('cf', "CF"),
         ('ss', "SS"),
         ('sn', "SN"),
    ], string='Type of declaration', required=True)
    date = fields.Date('Date of declaration', select=True, required=True) 
    valeur_facture = fields.Float('value of declaration', required=True)
    partner_id = fields.Many2one('res.partner', 'Supplier', required=True)
    transit_charges_previsionnel = fields.Float('Transit charges previsionnel', required=True)
    supplier_invoice_number = fields.Char('Supplier Invoice Number', size=64, required=True)
    date_invoice = fields.Date('Date invoice', select=True, required=True)
    line_ids = fields.One2many('declaration.line', 'name', string='Declaration Line')
    state = fields.Selection([('draft', 'Draft'), ('validate', 'Validate')], string='Status', readonly=True, select=True, default='draft')

    @api.multi
    def action_validate(self):
        """ Changes state to validate.
        @return: True
        """
        res = False
        value = 0
        if self.line_ids:
            for line in self.line_ids:
                value=value+line.value
        if self.valeur_facture != value:
            res = True
            raise except_orm(_('Warnning:'), _('Value declaration is different to value line declaration'))
        if self.valeur_facture == 0:
            res = True
            raise except_orm(_('Warnning:'), _('Value declaration is 0'))
        self.write({'state': 'validate'})
        return res

class declaration_line(models.Model):
    _name = 'declaration.line'
    _inherit = ['mail.thread']
    _description = "Appurement"

    @api.one
    @api.depends('quantity','value','invoice_lines')
    def _cal_value_quantity_rest_appured(self):
        qty=0
        value=0
        for line in self.invoice_lines:
            qty = qty + line.quantity_appured
            value = value + line.value_appured
        self.value_rest = self.value - value
        self.quantity_rest = self.quantity - qty

    name = fields.Many2one('declaration', string='Declaration')
    date = fields.Date(string='Date of declaration', related='name.date', readonly=True)
    code_ngp_id = fields.Many2one('code.ngp', string='Name Code NGP')
    code_ngp = fields.Char(string='Code NGP', related='code_ngp_id.code_ngp', readonly=True, store=True)
    quantity = fields.Float(string='Quantity')
    value = fields.Float(string='Value')
    invoice_lines = fields.One2many('appurement.line', 'declaration_line_id', string='Declaration Line')
    state = fields.Selection([('not_appured', 'Not Appured'), ('appured', 'Appured')], string='Status', readonly=True, select=True, default='not_appured')
    value_rest = fields.Float(string="Value rest appured", compute='_cal_value_quantity_rest_appured', readonly=True, store=True)
    quantity_rest = fields.Float(string="Quantity rest appured", compute='_cal_value_quantity_rest_appured', readonly=True, store=True)

    @api.multi
    def action_appured(self):
        """ Changes state to appured.
        @return: True
        """
        qty=0
        value=0
        message = ""
        res = False
        if self.invoice_lines:
            for line in self.invoice_lines:
                qty=qty+line.quantity_appured
                value=value+line.value_appured
                if self.code_ngp != line.invoice_line_id.product_id.code_ngp:
                    res=True
                    message = message + "Code NGP line invoice" + "[" + line.invoice_line_id.product_id.name + "]" + "is different to NGP declaration," + " "
                if line.invoice_line_id.value_rest_appured < 0:
                    res=True
                    message = message + "Quantity line invoice is alredy appured" + "[" + line.invoice_line_id.product_id.name + "]" + "," + " "
                if line.invoice_line_id.quantity_rest_appured < 0:
                    res = True
                    message = message + "Value line invoice is alredy appured" + "[" + line.invoice_line_id.product_id.name + "]" + "," + " "
        else:
            message = message + "Not line invoice is appured" + "," + " "
            res = True
        if qty != self.quantity:
            message = message + "Quantity declaration is different to quantity appured"+","+" "
            res = True
        if value != self.value:
            message = message + "Value declaration is > to Value appured" + "," + " "
            res = True
        if res == True:
                raise except_orm(_('Warnning:'), _(message))
        self.write({'state': 'appured'})
        return res

    @api.multi
    def action_force_appured(self):
        """ Changes state to not_appured.
        @return: True
        """
        self.write({'state': 'appured'})

class appurement_line(models.Model):
    _name = 'appurement.line'
    _inherit = ['mail.thread']
    _description = "Appurement Line"

    def _get_default_quantity(self):
        return self.invoice_line_id.quantity_rest_appured

    def _get_default_value(self):
        return self.invoice_line_id.value_rest_appured

    declaration_line_id = fields.Many2one('declaration.line', string='Declaration Line')
    invoice_line_id = fields.Many2one('account.invoice.line', string='Invoice Line')
    quantity = fields.Float(string='Quantity', related='invoice_line_id.quantity', readonly=True)
    price_unit = fields.Float(string='Price Unit', related='invoice_line_id.price_unit', readonly=True)
    price_subtotal = fields.Float(string='Amount', related='invoice_line_id.price_subtotal', readonly=True)
    value_appured = fields.Float(string='Value Appured', default=_get_default_value)
    quantity_appured = fields.Float(string='Quantity Appured', default=_get_default_quantity)
    value_rest_invoice = fields.Float(string="Value rest invoice",  related='invoice_line_id.value_rest_appured', readonly=True)
    quantity_rest_invoice = fields.Float(string="Quantity rest invoice",  related='invoice_line_id.quantity_rest_appured', readonly=True)

class account_invoice(models.Model):
    _name = "account.invoice"
    _inherit = "account.invoice"
    
    # compute declaration_id
    @api.one
    @api.depends('partner_id','supplier_invoice_number')
    def _get_declaration_id(self):      
        declarations=self.env['declaration'].search([('partner_id','=',self.partner_id.id), ('supplier_invoice_number', '=', self.supplier_invoice_number)])
        for declaration in declarations:
	        if declaration and self.type=='in_invoice' and self.supplier_invoice_number != False:
		        self.declaration_id=declaration.id
	        else:
		        self.declaration_id=False



    declaration_id = fields.Many2one('declaration', string='Declaration', compute='_get_declaration_id', store=True)
    customs_clearance_id = fields.Many2many('customs.clearance', 'account_invoice_clearance_rel', 'invoice_id', 'customs_clearance_id',  'Customs Clearance', copy=False)


    # onchange supplier_invoice_number
    @api.multi
    def onchange_supplier_invoice_number(self, partner_id, supplier_invoice_number):
        values = {}
        declaration=self.env['declaration'].search([('partner_id','=', partner_id), ('supplier_invoice_number', '=', supplier_invoice_number)])
        if declaration and self.type=='in_invoice':
            values['declaration_id'] = declaration.id
        return {'value': values}

class account_invoice_line(models.Model):
    _name = "account.invoice.line"
    _inherit = "account.invoice.line"

    @api.one
    def _cal_value_quantity_rest_appured(self):
        qty=self.quantity
        value=self.price_subtotal
        appurement_lines = self.env['appurement.line'].search([('invoice_line_id', '=', self.id)])
        for line in appurement_lines:
            qty=qty-line.quantity_appured
            value=value-line.value_appured
        self.quantity_rest_appured=qty
        self.value_rest_appured=value

    value_rest_appured = fields.Float(string="Value rest appured", compute='_cal_value_quantity_rest_appured', readonly=True)
    quantity_rest_appured = fields.Float(string="Quantity rest appured", compute='_cal_value_quantity_rest_appured', readonly=True)
    type = fields.Selection(string='Type', related='invoice_id.type', readonly=True)
    state = fields.Selection(string='Status', related='invoice_id.state', readonly=True)
    number_invoice = fields.Char(string='Invoice Number', related='invoice_id.number', readonly=True)

    @api.multi
    def name_get(self):

        res = super(account_invoice_line, self).name_get()
        data = []
        for line in self:
            display_value = ''
            display_value += '['
            display_value += line.invoice_id.number or ""
            display_value += ']'
            display_value += line.name or ""
            data.append((line.id, display_value))
        return data


class customs_clearance(models.Model):
    _name = 'customs.clearance'
    _inherit = ['mail.thread']
    _description = "Customs Clearance"

    record_number = fields.Char(String="Record number", required=True, readonly=True, states={'draft':[('readonly',False)]})
    clearance_date = fields.Date(string="Clearance Date", required=True, readonly=True, states={'draft':[('readonly',False)]})
    clearance_line_ids = fields.One2many('customs.clearance.line', 'customs_clearance_id',string='Customs Clearance Line', readonly=True, states={'draft':[('readonly',False)]})
    invoice_ids = fields.Many2many('account.invoice', 'account_invoice_clearance_rel','customs_clearance_id', 'invoice_id', 'Invoices', readonly=True, states={'draft':[('readonly',False)]})
    state = fields.Selection([('draft', 'Draft'), ('validated', 'Validated')], string='Status', select=True, default='draft', readonly=True)


    @api.multi
    def onchange_invoice_update_clearance_line(self,invoice_ids):
        res = {
            'value': {'clearance_line_ids': []},
        }
        vals = self.recompute_customs_clearance(invoice_ids)
        for key in vals.keys():
            res[key].update(vals[key])
        return res

    @api.multi
    def recompute_customs_clearance(self,invoices_ids):
        res = {
            'value': {'clearance_line_ids': []},
        }
        sqlstr="""SELECT
                        product_template.code_ngp,
                        sum(account_invoice_line.price_subtotal),
                        sum(account_invoice_line.quantity)
                    FROM account_invoice_line, product_product,	product_template
		            WHERE account_invoice_line.product_id = product_product.id
                        and product_product.product_tmpl_id = product_template.id
                        and account_invoice_line.invoice_id in %s
                    GROUP BY product_template.code_ngp
                    ORDER BY product_template.code_ngp
	    """
        if invoices_ids[0][2]:
            querry=self._cr.execute(sqlstr, (tuple(invoices_ids[0][2]), ))
            results=self._cr.fetchall()
            for valeur in results:
                ngp=self.env['code.ngp'].search([('code_ngp','=',valeur[0])])
                if ngp:
                    ngp_id=ngp.id
                else:
                    ngp_id=False
                rs = {
                    'code_ngp_id':ngp_id,
                    'code_ngp':valeur[0],
                    'value_saled':valeur[1],
                    'quantity_saled':valeur[2],
                    }
                res['value']['clearance_line_ids'].append(rs)

        return res

    @api.multi
    def action_validate(self):
        self.write({'state':'validated'})

class customs_clearance_line(models.Model):
    _name = 'customs.clearance.line'
    _description = "Customs Clearance Line"

    @api.one
    @api.depends('code_ngp')
    def _get_ngp_id(self):
        ngp=self.env['code.ngp'].search([('code_ngp','=',self.code_ngp)])
        if ngp:
            self.code_ngp_id=ngp.id
        else:
            self.code_ngp_id=False


    customs_clearance_id= fields.Many2one('customs.clearance', string='Customs Clearance' )
    declaration_id = fields.Many2one('declaration', string='Declaration')
    code_ngp_id = fields.Many2one('code.ngp', compute="_get_ngp_id", string='Name Code NGP')
    code_ngp = fields.Char(string='Code NGP', readonly=True, store=True)
    value_saled = fields.Float(string='Value Saled')
    quantity_saled = fields.Float(string='Quantity Saled')
    value_appured = fields.Float(string='Value Appured')
    quantity_appured = fields.Float(string='Quantity Appured')