from openerp import api, fields, models, _
from openerp.tools import amount_to_text
from openerp.tools.amount_to_text import amount_to_text_fr
from datetime import datetime
from dateutil.relativedelta import relativedelta


class payment_order(models.Model):
    _inherit = 'payment.order'
    
    @api.one
    def _get_currency_symbol(self):
        for line in self.line_ids:
            self.symbol=line.currency.symbol

    gerant_id = employee_id= fields.Many2one('hr.employee',string="Gerant", domain="[('department_id','=',1),('cin_id','!=',False)]")
    symbol = fields.Char(string='symbol', compute="_get_currency_symbol")
    num_import = fields.Char(string='Numero Titre Import')
    with_honor = fields.Boolean("with honor")
    with_info = fields.Boolean("with information file")

    


    


#hr_employee()