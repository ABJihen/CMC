from openerp import models, fields

class AccountInvoiceInherit(models.Model):
    _inherit = "account.invoice"

    date_declaration= fields.Date(related="sale_declaration_id.date_declaration",string="date declaration")