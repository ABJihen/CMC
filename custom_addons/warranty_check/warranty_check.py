
from openerp import models, fields, api,_

class warranty_check(models.Model):
    _name = 'warranty.check'
    _description = "Warranty Check"
    _inherit =["mail.thread"]


    partner_id =  fields.Many2one('res.partner', required=True,String="Partner",readonly=True, states={'draft':[('readonly',False)]})
    name_of_guarantor = fields.Char('Name of guarantor',readonly=True, states={'draft':[('readonly',False)]})
    check_number = fields.Char('Check number',required=True,readonly=True, states={'draft':[('readonly',False)]})
    bank_id =  fields.Many2one('res.bank', required=True,String="Bank",readonly=True, states={'draft':[('readonly',False)]})
    check_amount = fields.Float(String="Amount",required=True,readonly=True, states={'draft':[('readonly',False)]})
    currency_id= fields.Many2one('res.currency', required=True, String="Currency", readonly=True, states={'draft':[('readonly',False)]})
    cc_check_amount = fields.Float(String="CC Amount", required=True, readonly=True, states={'draft':[('readonly',False)]})
    date_due = fields.Date('Date due', readonly=True, states={'draft':[('readonly',False)]})
    observation = fields.Text(string='Observation')
    state = fields.Selection(
            [('draft','Draft'),
             ('validated','Validated'),
             ('returned','Returned'),
             ('transfers','Transfers')
            ], 'Status',default='draft', readonly=True, track_visibility='onchange', copy=False,
            help=' * The \'Draft\' status is used when a user is encoding a new and unconfirmed check. \
                        \n* The \'Validated\' when the check is validated, \
                        \n* The \'Returned\' status is used when user return check to the partner'
                 '\n* The \'transfers\' status is used when user transfer check to the portfolios.')

    @api.multi
    def action_validate(self):
        # go from draft state to validate state
        self.write({'state': 'validated'})
        return True

    @api.multi
    def action_return(self):
        # go from draft state to return state
        self.write({'state': 'returned'})
        return True

    @api.multi
    def action_transfers(self):
        # go from draft state to transfers state
        self.write({'state': 'transfers'})
        return True


