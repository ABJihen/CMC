from openerp import api, fields, models, _
from openerp.tools import amount_to_text
from openerp.tools.amount_to_text import amount_to_text_fr
from datetime import datetime
from dateutil.relativedelta import relativedelta


class account_voucher(models.Model):
    _inherit = 'account.voucher'

    

    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], related='partner_id.resident', string='Resident', select=True,  readonly=True)
    origin_currency_id= fields.Many2one('res.currency', string="Paiement Currency")
    origin_amount = fields.Float(string="Paiement Amount")

    




    


    


#hr_employee()