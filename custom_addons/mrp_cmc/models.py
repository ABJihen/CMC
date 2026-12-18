# -*- coding: utf-8 -*-
from openerp import models, fields, api
import openerp.addons.decimal_precision as dp


class mrp_bom_line(models.Model):

    _inherit = "mrp.bom.line"
    _name = "mrp.bom.line"
    
    purchase_cost_price = fields.Float(string='Cost price', related='product_id.purchase_cost_price', digits=dp.get_precision('Product Price'), store=False)
        
        
class mrp_production(models.Model):

    _inherit = "mrp.production"
    _name = "mrp.production"

    partner_id = fields.Many2one('res.partner', 'Partner')
