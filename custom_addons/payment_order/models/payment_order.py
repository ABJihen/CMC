from openerp import api, fields, models, _
from openerp.tools import amount_to_text
from openerp.tools.amount_to_text import amount_to_text_fr
import openerp.addons.decimal_precision as dp
from datetime import datetime
from dateutil.relativedelta import relativedelta


class payment_order(models.Model):
    _inherit = 'payment.order'


    @api.one
    def _get_bank_name(self):
        for bank in self.mode.bank_id:
            self.bank_name=bank.bank_name

    @api.one
    def _get_currency(self):
        for line in self.line_ids:
            self.currency=line.currency.name

    @api.one
    def _get_employee_id(self):
        st = self.env['hr.employee'].search([('user_id', '=', self.user_id.id)])
        self.employee_id=st

    @api.one
    def _get_total(self):
        for line in self.line_ids:
            self.total_amount += line.amount_currency

    order_type = fields.Selection(
        [('transfer_order_simple', 'Transfer Order Simple'), ('transfer_order_C_D', 'Transfer Order Contradiction File'),
         ('transfer_order_intern', 'Transfer Order Intern'),('transfer_order_financial_currency', 'Transfer Order Financial Currency'),
         ('transfer_order_C_D_fin_cur', 'Transfer Order Contradiction File Financial Currency')],
        string="Type operation", states={'draft': [('readonly', False)]})

    #amount = fields.Float('Amount ', digits=(16, 2),required = True)
    partner_id= fields.Many2one('res.partner', string="Partner")
    bank_id_destination= fields.Many2one('res.partner.bank', 'Destination Bank Account')
    bank_name = fields.Char('bank name', compute='_get_bank_name')
    new_date_maturity = fields.Date('new date maturity')
    with_negociation = fields.Boolean("with negociation")
    currency = fields.Char(string='currency', compute="_get_currency")
    nbr_month = fields.Integer(string="Number of month")
    employee_id= fields.Many2one('hr.employee',string="employee", compute='_get_employee_id')
    bank_ids = fields.Many2one('res.partner.bank', "Bank account",)
    bank_service = fields.Char("charged customer")
    total_amount = fields.Float('total amount', compute="_get_total")


    def _cal_diff_date(self):

        mounth_date = 0.0

        if self.new_date_maturity:
            for line in self.line_ids:
                mounth_date= (self.new_date_maturity - line.ml_date_maturity).days

        return mounth_date
    #
    # @api.onchange('line_ids')
    # def _check_change_currency(self):
    #     for line in self.line_ids:
    #         self.bank_id_destination = bank

    @api.onchange('partner_id')
    def _check_change_destination(self):
        for bank in self.partner_id.bank_ids:
            self.bank_id_destination = bank

    @api.onchange('nbr_month')
    def _check_new_date_maturity(self):
        month=self.nbr_month
        self.new_date_maturity= datetime.now() + relativedelta(months=month)


    @api.multi
    def amount_to_text_fr(self, amount, currency):
        return amount_to_text_fr(amount, currency)


    @api.multi
    def payment_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'payment_order.report_payment_order')

    @api.multi
    def transfer_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'payment_order.report_transfer_order')

    @api.multi
    def sworn_statement_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'payment_order.report_sworn_statement')

    @api.multi
    def financial_currency_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'payment_order.report_financial_currency')

    @api.multi
    def technique_file_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'payment_order.report_technique_file')



class hr_employee(models.Model):
    _inherit = 'hr.employee'


    cin_id= fields.Char('CIN No')
    issue_date= fields.Date('issue date')



#hr_employee()