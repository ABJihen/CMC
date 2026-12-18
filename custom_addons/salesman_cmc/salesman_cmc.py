# -*- coding: utf-8 -*-

from openerp import models, fields, api

class res_partner(models.Model):

    _inherit = "res.partner"
    _name = "res.partner"
           
    salesman = fields.Boolean(string='Salesman', help='Check this box if this contact is a salesman.')
    categ_rel_ids = fields.One2many('partner.categ.rel', 'partner_id', string='sales mans')
    categ_part_rel_ids = fields.One2many('partner.categ.rel', 'salesman_id')

        
class product_category(models.Model):

    _inherit = "product.category"
    _name = "product.category"
   
    partner_rel_ids = fields.One2many('partner.categ.rel', 'categ_id')


class partner_categ_rel(models.Model):

    _name = "partner.categ.rel"
    _description = "Relation Partner and Product Category"

    categ_id = fields.Many2one('product.category', string='Product Category', required=True)
    partner_id = fields.Many2one('res.partner', string='Partner', domain=[('customer','=',True)], required=True)
    salesman_id = fields.Many2one('res.partner', string='Salesman', domain=[('salesman','=',True)], required=True) 
    state_id = fields.Many2one(related='partner_id.state_id', relation='res.country.state',  string='Region', store=True)
    salesman_goal_n = fields.Float(string="Salesman Goal N")
    partner_potentiel = fields.Float(string="Partner Potentiel")
    
    _sql_constraints = [('rel_unique', 'unique(partner_id, categ_id)', 'This relation already exist!!'),]    
