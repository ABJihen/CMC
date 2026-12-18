from openerp import api, fields, models, _


class carrier_program(models.Model):
    _name = 'carrier.program'
    _description = "Carrier Program"
    _inherit =["mail.thread"]
    _order = 'sequence DESC'

    sequence = fields.Char(string='Number Carrier Program')
    partner_id = fields.Many2one('res.partner', string='Name of deliverer', readonly=True, states={'draft': [('readonly', False)]})
    state = fields.Selection([('draft', 'Draft'), ('validated', 'Validated'), ('cancel', 'Cancel'),], string='Status', readonly=True, select=True, default='draft')
    date = fields.Datetime(string="Delivery Date")
    region = fields.Many2one('res.country.state', string='Region')
    observation = fields.Text(string='Observation')
    date_program = fields.Date(string='Date Program')
    type_program = fields.Selection([('Counter', 'Counter'), ('quick_post', 'Quick post'), ('louage', 'Louage'), ('delivery', 'Delivery')], string='Type program')
    picking_ids = fields.Many2many('stock.picking', 'stock_picking_carrier_rel','carrier_program_id', 'picking_id', 'Stock Picking', copy=False)

    @api.model
    def create(self, vals):
        vals['sequence'] = self.env['ir.sequence'].get('seq.number.carrier')
        return super(carrier_program, self).create(vals)

    @api.multi
    def carrier_print(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'delivery_carrier.report_carrier_program')

    @api.multi
    def action_cancel(self):
        self.write({'state':'cancel'})

    @api.multi
    def action_validate(self):
        self.write({'state':'validated'})

    @api.multi
    def action_reopen(self):
        self.write({'state':'draft'})

    @api.multi
    def action_refresh(self):
        picking_ids=self.env['stock.picking'].search([('partner_id.state_id.id','=',self.region.id),('picking_type_code','=','outgoing'),
                                                      ('date_done','>=',self.date),('state','=','done'),('carrier_program_ids','=',False)])
        if picking_ids:
            self.write({'picking_ids': [(4,picking_ids.ids)],})

class stock_picking(models.Model):
    _inherit = "stock.picking"

    carrier_program_ids = fields.Many2many('carrier.program', 'stock_picking_carrier_rel', 'picking_id', 'carrier_program_id',  'Carrier Program', copy=False)
    product_type = fields.Char(string='Product Type')







