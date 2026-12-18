import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)



class res_partner(models.Model):
    _name = "res.partner"
    _inherit = ["res.partner"]
    
    
    
    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string='Resident', select=True, track_visibility='onchange')
    insured = fields.Selection([('O', 'Assure'),('N', 'Non assure'), ('S', 'Suspendu'), ('R', 'Refus')],string='Status', select=True, track_visibility='onchange')
    blocked = fields.Boolean(String='Blocked', track_visibility='onchange')
    active = fields.Boolean('Active', track_visibility='onchange')
    customer = fields.Boolean('Customer', help="Check this box if this contact is a customer.", track_visibility='onchange')
    supplier = fields.Boolean('Supplier', help="Check this box if this contact is a supplier. If it's not checked, purchase people will not see it when encoding a purchase order.", track_visibility='onchange')

    
    
    
    