from openerp import api, fields, models, _


class provisional_voucher(models.Model):
    _name = 'provisional.voucher'
    _description = "Provisional Voucher"
    _inherit =["mail.thread"]
    _order = 'sequence, id'



    sequence = fields.Char(string='Number Provisional Voucher')
    date = fields.Date(string="Date", readonly=True, states={'draft': [('readonly', False)]})
    payment_term = fields.Many2one('account.payment.term', string='Payment Term', readonly=True, states={'draft': [('readonly', False)]})
    reference = fields.Char( string='Reference', readonly=True, states={'draft': [('readonly', False)]})
    amount = fields.Float(string='Amount', readonly=True, states={'draft': [('readonly', False)]})
    bank = fields.Many2one('res.bank', string='Bank', readonly=True, states={'draft': [('readonly', False)]})
    porter = fields.Char(string='Porter', readonly=True, states={'draft': [('readonly', False)]})
    beneficiary = fields.Char( string='Beneficiary', readonly=True, states={'draft': [('readonly', False)]})
    observation = fields.Text(string='Observation', readonly=True, states={'draft': [('readonly', False)]})
    state = fields.Selection([('draft', 'Draft'), ('confirmed', 'Confirmed'), ('validated', 'Validated'), ('appured', 'Appured'), ('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')


    @api.model
    def create(self, vals):
        vals['sequence'] = self.env['ir.sequence'].get('seq.number.provisional.voucher')
        return super(provisional_voucher, self).create(vals)

    @api.multi
    def voucher_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'provisional_voucher.report_provisional_voucher')

    @api.multi
    def action_cancel(self):
        self.write({'state':'cancel'})

    @api.multi
    def action_validate(self):
        self.write({'state':'validated'})

    @api.multi
    def action_confirmed(self):
        self.write({'state': 'confirmed'})

    @api.multi
    def action_appured(self):
        self.write({'state': 'appured'})