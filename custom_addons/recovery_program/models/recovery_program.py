from openerp import api, fields, models, _


class recovery_program(models.Model):
    _name = 'recovery.program'
    _description = "Recovery Program"
    _inherit =["mail.thread"]
    _order = 'name, id'

    name = fields.Char(string='Number Recovry Program')
    partner_id = fields.Many2one('res.partner', string='Name of deliverer', readonly=True, states={'draft': [('readonly', False)]})
    state = fields.Selection([('draft', 'Draft'), ('validated', 'Validated'), ('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')
    date = fields.Datetime(string="Recovery Date")
    region = fields.Many2one('res.country.state', string='Region')
    line_ids = fields.One2many('recovery.program.line', 'recovery_program_id', string='Recovery Program Line')

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('seq.number.recovery')
        return super(recovery_program, self).create(vals)

    @api.multi
    def recovery_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'recovery_program.report_recovery_program')

    @api.multi
    def action_cancel(self):
        self.write({'state':'cancel'})

    @api.multi
    def action_validate(self):
        self.write({'state':'validated'})
        
    @api.multi
    def action_reopen(self):
        self.write({'state':'draft'})
    
class recovery_program_line(models.Model):
    _name = 'recovery.program.line'
    _description = "Recovery Program Line"

    recovery_program_id= fields.Many2one('recovery.program', string='Recovery Program')
    partner_id = fields.Many2one('res.partner', string='Customer')
    observation = fields.Text(string='Observation')
    state = fields.Selection([('not_received', 'Not Received'), ('received', 'Received')], string='Status', readonly=True, select=True, default='not_received')
    property_payment_term = fields.Many2one(string='Payment Term', related='partner_id.property_payment_term', relation='res.partner', readonly=True)
    
    @api.multi
    def action_received(self):
        self.write({'state':'received'})

    @api.multi
    def action_not_received(self):
        self.write({'state':'not_received'})        


