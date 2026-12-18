import time
from datetime import datetime
from dateutil.relativedelta import relativedelta
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _

class non_inventory_wizard(models.TransientModel):
    _name = 'non.inventory.wizard'

    from_date = fields.Date('From', default=(datetime.today() - relativedelta(years=1)).strftime('%Y-01-01'))
    to_date = fields.Date('To', default=time.strftime('%Y-12-31'))

    @api.multi
    def action_open_window(self):
        domain = []
        if (self.from_date and not self.to_date):
            domain.append('|')
            domain.append(('last_inventory_date', '=', False))
            domain.append(('last_inventory_date', '<', self.from_date))
        if (self.to_date and not self.from_date):
            domain.append('|')
            domain.append(('last_inventory_date', '=', False))
            domain.append(('last_inventory_date', '>', self.to_date))
        if (self.to_date and self.from_date):
            domain.append('|')
            domain.append('|')
            domain.append(('last_inventory_date', '=', False))
            domain.append(('last_inventory_date', '>', self.to_date))
            domain.append(('last_inventory_date', '<', self.from_date))

        return {
            'name': _('Non inventory Line'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model': 'stock.non.inventory.line',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu',
            'view_id': False,
            'search_view_id': False,
        }


