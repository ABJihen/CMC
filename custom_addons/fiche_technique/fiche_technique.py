# -*- coding: utf-8 -*-

from openerp import models, fields, api, _

        
class product_template(models.Model):
    _name = "product.template"
    _inherit = "product.template"

    composition = fields.Char(string='Composition', size=60)
    semi_finished = fields.Char(string='Semi Finished', size=60)     
    color = fields.Char(string='Color', size=60)        
    transparent = fields.Boolean(string='Transparent')
    printing_processing = fields.Selection([('yes','Yes'),('no','No'),], 'Printing Processing')
    adhesif = fields.Selection([('simple','Simple'),('double','Double'),], 'Adhesif')
    zip = fields.Selection([('normal','Normal'),('curseur','curseur'),], 'Zip')
    width = fields.Char(string='width', size=60) 
    bouton = fields.Char(string='Bouton', size=60)     
    micronas = fields.Char(string='Micronas', size=60)
    dimension = fields.Char(string='Dimension', size=60)
    theoretical_weight = fields.Char(string='Theoretical weight', size=60)
    shape = fields.Char(string='Shape', size=60)
    diameter = fields.Char(string='Diameter', size=60)        
    number = fields.Float(string='Nbre')
    printing = fields.Selection([('yes','Yes'),('no','No'),], 'Printing')   
    packing = fields.Selection([('piece','Piece'),('roll','Roll'),], 'Packing')
    operating_range_ids = fields.One2many('operating.range', 'product_tmpl_id', string='Operating range') 
    cliche_ids = fields.One2many('cliche.cliche', 'product_tmpl_id', string='Cliche')

class cliche_cliche(models.Model):
    _name = "cliche.cliche" 
    _description = "Cliche"
    
    code_cliche = fields.Char(string='Code Cliche', size=60)
    color_cliche = fields.Char(string='Color Cliche', size=60)  
    product_tmpl_id = fields.Many2one('product.template', string='Product Template', required=True, ondelete='cascade')
    
class operating_range(models.Model):
    _name = "operating.range" 
    _description = "Operating range"
    
    operation_id = fields.Many2one('operation', string='Operation')
    machine_id = fields.Many2one('machine', string='Machine')
    temps = fields.Char(string='Temps (min/1000 pieces)', size=60)
    weight = fields.Char(string='weight (Kg/min)', size=60) 
    product_tmpl_id = fields.Many2one('product.template', string='Product Template', required=True, ondelete='cascade')
    
class operation(models.Model):
    _name = "operation" 
    _description = "Operation"
    
    name = fields.Char(string='Name')
    code = fields.Char(string='Code')
    
class machine(models.Model):
    _name = "machine" 
    _description = "Machine"
    
    name = fields.Char(string='Name')
    code = fields.Char(string='Code')    