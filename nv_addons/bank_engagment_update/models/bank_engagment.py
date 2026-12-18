from openerp import api, fields, models, _
import openerp.addons.decimal_precision as dp
from datetime import datetime, date, timedelta
import openerp

class bank_engagment(models.Model):
    _inherit = 'bank.engagment'
    

    type_operation = fields.Selection([('financial_export', 'Financial Export'), ('cmt', 'CMT'), ('consolidation', 'Consolidation'),('loan','Loan'),('financial_currency', 'Financial Currency'),('credit_letter', 'credit letter'),('aval', 'AVAL'),('caution','Caution')], string="Type operation", readonly=True, states={'draft':[('readonly',False)]})
    