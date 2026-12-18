# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

import time
from datetime import datetime
from dateutil.relativedelta import relativedelta
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _

class rate_echeance_decaissement(models.TransientModel):
    _name = 'rate.echeance.decaissement'
    _description = 'Rate Echeance Decaissement'
    
    periode = fields.Integer('Periode', default=30, required=True)
            
    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        domain = []
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['periode'] = data['periode']
        
        return {
            'name': _('Report Rate Echeance Decaissement'),
            'context': ctx,
            'view_type': 'kanban',
            'view_mode': 'kanban',
            'res_model':'report.rate.echeance.decaissement',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }

class rate_echeance_encaissement(models.TransientModel):
    _name = 'rate.echeance.encaissement'
    _description = 'Rate Echeance Encaissement'
    
    periode = fields.Integer('Periode', default=30, required=True)
            
    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        domain = []
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['periode'] = data['periode']

        return {
            'name': _('Report Rate Echeance Encaissement'),
            'context': ctx,
            'view_type': 'kanban',
            'view_mode': 'kanban',
            'res_model':'report.rate.echeance.encaissement',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }
        
class salesman_evolution_turnover(models.TransientModel):
    _name = 'salesman.evolution.turnover'
    _description = 'Salesman Evolution Turnover'
       
    from_date = fields.Date('From', default=(datetime.today() - relativedelta(years=1)).strftime('%Y-01-01'))
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))
    salesman_id = fields.Many2one('res.partner',string='Salesman',domain=[('salesman','=','True')], required=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    state_id = fields.Many2one('res.country.state',  string='Region')    
     
            
            
    @api.multi
    def action_open_window(self, data):
        context = self._context
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date)) 
        if (self.salesman_id):
            domain.append(('salesman_id','=',self.salesman_id.id))
        if (self.state_id):
            domain.append(('state_id','=',self.state_id.id)) 
        if(self.categ_id):  
            categ_ids = self.env['product.category'].search([('parent_id',
                             'child_of', [self.categ_id.id])], order='id')  
            domain.append(('categ_id','in',categ_ids.ids))
            
        return {
            'name': _('Report Salesman Evolution Turnover'),
            'context': context,
            'view_type': 'graph',
            'view_mode': 'graph',
            'res_model':'report.salesman.evolution.turnover',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }

class rate_conversion_devis(models.TransientModel):
    _name = 'rate.conversion.devis'
    _description = 'Rate Conversion Devis'
       
    from_date = fields.Date('From', default= time.strftime('%Y-01-01'), required=True)
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'), required=True)
    salesman_id = fields.Many2one('res.partner',string='Salesman',domain=[('salesman','=','True')], required=True)
            
    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        domain = []
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['from_date'] = data['from_date']
        ctx['to_date'] = data['to_date']
        ctx['salesman_id'] = data['salesman_id'][0]
            
        return {
            'name': _('Report Rate Conversion Devis'),
            'context': ctx,
            'view_type': 'Kanban',
            'view_mode': 'kanban',
            'res_model':'report.rate.conversion.devis',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }  

class customer_inactive(models.TransientModel):
    _name = 'customer.inactive'
    _description = 'Customer inactive'

    from_date = fields.Date('From', default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))

    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        domain = []
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['from_date'] = data['from_date']
        ctx['to_date'] = data['to_date']

        return {
            'name': _('Report Customer inactive'),
            'context': ctx,
            'view_type': 'kanban',
            'view_mode': 'kanban',
            'res_model':'report.customer.inactive',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }
        
class ca_partner_traditionnal(models.TransientModel):
    _name = 'ca.partner.traditionnal'
    _description = 'CA Partner Traditionnal'
    
    date = fields.Date('Date Created', required=True)
    date_invoiced = fields.Date('CA from', required=True)
            
    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        domain = []
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['date'] = data['date']
        ctx['date_invoiced'] = data['date_invoiced']
        
        return {
            'name': _('Report CA Partner Traditionnal'),
            'context': ctx,
            'view_type': 'kanban',
            'view_mode': 'kanban',
            'res_model':'report.ca.partner.traditionnal',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }
        
class ca_new_product(models.TransientModel):
    _name = 'ca.new.product'
    _description = 'CA New Product'
    
    date = fields.Date('Date Created', required=True)
    date_invoiced = fields.Date('CA from', required=True)
    
    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        domain = []
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['date'] = data['date']
        ctx['date_invoiced'] = data['date_invoiced']
        
        return {
            'name': _('Report CA New Product'),
            'context': ctx,
            'view_type': 'kanban',
            'view_mode': 'kanban',
            'res_model':'report.ca.new.product',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }  
        
class discount_moyen(models.TransientModel):
    _name = 'discount.moyen'
    _description = 'Discount Moyen'
    
    categ_id = fields.Many2one('product.category', 'Product Category', required=True)
            
    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        domain = []
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['categ_id'] = data['categ_id'][0] or {}
        
        return {
            'name': _('Report Discount Moyen'),
            'context': ctx,
            'view_type': 'kanban',
            'view_mode': 'kanban',
            'res_model':'report.discount.moyen',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }  

class marge_brute(models.TransientModel):
    _name = 'marge.brute'
    _description = 'Rate Marge Brute'
    
    product_id = fields.Many2one('product.product', 'Product')
            
    @api.multi
    def action_open_window(self, data):
        domain = []
        if (self.product_id):
            domain.append(('product_id','>=',self.product_id.id))
            
        return {
            'name': _('Rate Marge Brute'),
            'context': {'search_default_current_year': 1},
            'view_type': 'graph',
            'view_mode': 'graph',
            'res_model':'ca.marge.brute',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        } 

class evolution_payment(models.TransientModel):
    _name = 'evolution.payment'
    _description = 'Evolution time payment'
    
    partner_id = fields.Many2one('res.partner', 'Partner')
            
    @api.multi
    def action_open_window(self, data):
        domain = []
        if (self.partner_id):
            domain.append(('partner_id','>=',self.partner_id.id))
            
        return {
            'name': _('Evolution time payment'),
            'context': {'search_default_current_year': 1},
            'view_type': 'graph',
            'view_mode': 'graph',
            'res_model':'evolution.time.payment',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }         
       
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:        