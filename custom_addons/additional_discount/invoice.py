import openerp.addons.decimal_precision as dp
from openerp import models, fields, api, _
from common import AdditionalDiscountable
from openerp.exceptions import except_orm, Warning, RedirectWarning

class account_invoice(AdditionalDiscountable, models.Model):

    _inherit = "account.invoice"
    _description = 'Invoice'

    _line_column = 'invoice_line'
    _tax_column = 'invoice_line_tax_id'
               
    @api.one
    @api.depends('invoice_line.price_subtotal', 'tax_line.amount')
    def _compute_amount(self):
        super(account_invoice, self)._compute_amount()      

        amount_untaxed = sum(line.price_subtotal for line in getattr(self, self._line_column))
        add_disc = self.add_disc
        
        add_disc_amt = self.currency_id.round(amount_untaxed * add_disc / 100)
        
        self.add_disc_amt = add_disc_amt
        self.amount_net = self.amount_untaxed - add_disc_amt

            # we apply a discount on the tax as well.
            # We might have rounding issue
        self.amount_tax = self.currency_id.round(self.amount_tax * (100.0 - (add_disc or 0.0))/100.0)
        self.amount_total = self.amount_net + self.amount_tax
        
     
        
    add_disc = fields.Float('Additional Discount(%)',digits=(4,5),readonly=True, states={'draft':[('readonly',False)]}, default=0.0)
    add_disc_amt = fields.Float(compute='_compute_amount', method=True, digits= dp.get_precision('Sale Price'), string='Additional Disc Amt', store=True, multi='sums', help="The additional discount on untaxed amount.")
    amount_net = fields.Float(compute='_compute_amount', method=True, digits= dp.get_precision('Sale Price'), string='Net Amount', store=True, multi='sums', help="The amount after additional discount.")
    amount_untaxed = fields.Float(string='Subtotal', digits=dp.get_precision('Account'),
        store=True, readonly=True, compute='_compute_amount', track_visibility='always')
    amount_tax = fields.Float(string='Tax', digits=dp.get_precision('Account'),
        store=True, readonly=True, compute='_compute_amount')
    amount_total = fields.Float(string='Total', digits=dp.get_precision('Account'),
        store=True, readonly=True, compute='_compute_amount')
