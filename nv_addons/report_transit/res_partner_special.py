from openerp import models, tools, fields, api, _
from openerp.osv.fields import related


class res_partner_special(models.Model):
    _name = 'res.partner.special'
    
    
    partner_id=fields.Many2one('res.partner', string='Partner', required=True, domain="[('customer','=',True)]")
    resident=fields.Selection(related='partner_id.resident', string='Resident')

    