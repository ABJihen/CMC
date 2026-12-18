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
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _

class turnover_turnover(models.TransientModel):
    _name = 'turnover.turnover'
    _description = 'Turnover'
    
        
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))

    @api.multi
    def action_open_window(self):
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date))            
                               
        return {
            'name': _('Turnover by category'),
            'view_type': 'form',
            'view_mode': 'tree,form,graph',
            'res_model':'report.category.turnover',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }
        
    @api.multi
    def check_report(self):

        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'accounting_reporting.report_turnoverspecial_category',
        }



class turnover_month(models.TransientModel):
    _name = 'turnover.month'
    _description = 'Turnover By Month'
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To', default= time.strftime('%Y-12-31'))

    @api.multi
    def action_open_window(self):
       
                       
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date))                                    
            
        return {
            'name': _('Turnover By Month'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'report.month.turnover',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
            
        }



class turnover_salesman(models.TransientModel):
    _name = 'turnover.salesman'
    _description = 'Turnover Salesman'
    
    salesman= fields.Many2one('res.partner',string='Salesman',domain=[('salesman','=','True')])
    from_date = fields.Date('From', default=time.strftime('%Y-01-01') )
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))
    ca_currency = fields.Selection([('tnd','Dinars'),('eur','Euros')])
        
    @api.multi
    def action_open_window(self):
        
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date))
        if (self.salesman):
            domain.append(('salesman_id','=',self.salesman.id))
       
        return {
            'name': _('Turnover Salesman'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'report.salesman.categ.turnover.null',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }

    def xls_export(self, cr, uid, ids, context=None):
        data = self.read(cr, uid, ids[0], context=context)
        datas = {
            'report_id': (data.get('report_id') and
                          data['report_id'][0] or None),
            'report_name': (data.get('report_id') and
                            data['report_id'][1] or None),
            'report_design': (data.get('report_xml_id') and
                              data['report_xml_id'][1] or None),
            'ids': context.get('active_ids', []),
            'model': 'report.salesman.categ.turnover.null',
            'form': data,
        }

        return {
                    'type': 'ir.actions.report.xml',
                    'report_name': 'salesmanTurnoverXLS',
                    'datas': datas,
                }


class turnover_salesman_user(models.TransientModel):
    _name = 'turnover.salesman.user'
    _description = 'Turnover Salesman user'
    
    
    from_date = fields.Date('From', default=time.strftime('%Y-01-01') )
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))
    ca_currency = fields.Selection([('tnd', 'Dinars'), ('eur', 'Euros')])
        
    @api.multi
    def action_open_window(self):
        
        #context.update({'search_default_group_salesman':1})            
        user_id=self.env.user
        

        domain=['&',('salesman_id','=',user_id.partner_id.id),'|',('date','=',False),'&',
                    ('date','>=',self.from_date),
                    ('date','<=',self.to_date)]
         
       
        return {
            'name': _('Turnover Salesman User'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'report.salesman.user.categ.turnover.null',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }

    @api.multi
    def xls_export(self):

        self.ensure_one()
        user_id=self.env.user
        data = {}
        data['ids'] = self.env.context.get('active_ids', [])
        data['model'] = self.env.context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read()
        data['form'][0]['salesman']=[user_id.partner_id.id,user_id.partner_id.id]
        if self._context.get('xls_export')==1:
            return {
                        'type': 'ir.actions.report.xml',
                        'report_name': 'indicators.salesman_ca_categ_evolution_xls',
                        'datas': data,
                    }
        elif (self._context.get('xls_export')==2):

            return {
                        'type': 'ir.actions.report.xml',
                        'report_name': 'indicators.salesman_ca_evolution_xls',
                        'datas': data,
            }

        elif (self._context.get('xls_export')==3):

            return {
                        'type': 'ir.actions.report.xml',
                        'report_name': 'indicators.salesman_instance_xls',
                        'datas': data,
            }
    
class turnover_customer_analysis(models.TransientModel):
    _name = 'turnover.customer.analysis'
    _description = 'Turnover Customer Analysis'
         
    from_date = fields.Date('From', required=True,default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To', required=True, default=time.strftime('%Y-12-31'))           
    categ_id = fields.Many2one('product.category', 'Product Category', required=True)
    category_id = fields.Many2many('res.partner.category', id1='partner_id', id2='category_id', string='Tags')
    exl_inc = fields.Selection([('yes','Yes (Exclude)'),('no','No (Include)')],'Exclude Tags')
    actif_customer = fields.Boolean('Actif Customer')
               
    @api.multi
    def action_open_window(self):
        
        #mod_obj = self.env['ir.model.data']
        #result = mod_obj._get_id('accounting_reporting', 'view_turnover_customer_analysis_search')
        #id = mod_obj.read([result], ['res_id'])

        self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('turnover.customer.analysis.form.inherit', 'form'))
        view_res2 = self.env.cr.fetchone()[0]          

        self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('turnover.customer.analysis.tree', 'tree'))
        view_res = self.env.cr.fetchone()[0]      
        
        #if self.from_date:
            #context.update(date_from = data.from_date)
        #if self.to_date:
            #context.update(date_to = data.to_date) 
               
        domain=[('customer','=',True)]
        partner_ids=[]    
        actif_partner_ids=[]
        if(self.categ_id): 
            categ_ids = self.env['product.category'].search([('parent_id',
                             'child_of', [self.categ_id.id])], order="id")
            view_ids=self.env['report.category.turnover'].search([('date','>=',self.from_date),('date','<=',self.to_date)])
            view_browse=self.env['report.category.turnover'].read( view_ids.ids,['partner_id'])
            for view in view_browse:
                partner_ids.append(view['partner_id'][0])
            domain.append(('id','not in',partner_ids)) 

        if(self.actif_customer):
            categ_ids = self.env['product.category'].search([('parent_id', 'child_of', [self.categ_id.id])], order="id")
                            
            view_ids=self.env['report.category.turnover'].search([('categ_id','not in',categ_ids.ids),('date','>=',self.from_date),('date','<=',self.to_date)])
            view_browse=self.env['report.category.turnover'].read(view_ids,['partner_id'])
            for view in view_browse:
                actif_partner_ids.append(view['partner_id'][0])
            domain.append(('id','in',actif_partner_ids))
            domain.append(('id','not in',partner_ids))
        
        if(self.category_id):
            res_obj = self.env['res.partner']
            categ_ids=[]
            for categ in  self.env['res.partner.category'].browse(self.category_id.id):
                categ_ids.append(categ.id.id)
            partners=res_obj.search([('category_id','in',categ_ids)])   
            partner_ids.extend(partners)
            
        

            
        return {
            'name': _('Follow Turnover'),
            'view_type': 'form',
            "view_mode": 'tree',
            'res_model':'res.partner',
            'type': 'ir.actions.act_window',     
            'domain': domain,
            'views': [(view_res,'tree'), (view_res2,'form')],
            'view_id': False,
            'search_view_id': False
        }



class line_invoice_margin_wizard(models.TransientModel):
    _name = 'line.invoice.margin.wizard'
    _description = 'Sale Margin'
    
        
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))
    partner_id =fields.Many2one('res.partner', 'Partner')
    categ_id =fields.Many2one('product.category', 'Product Category')
    
    @api.multi
    def action_open_window(self):
       
        
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date))                                    
        if (self.partner_id):
            domain.append(('partner_id','=',self.partner_id.id)) 
        if(self.categ_id):  
            categ_ids = self.env['product.category'].search([('parent_id',
                             'child_of', [self.categ_id.id])], order='id')  
            domain.append(('categ_id','in',categ_ids.ids))
        return {
            'name': _('Sale Margin'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'line.invoice.margin',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }


class product_variation_wizard(models.TransientModel):
    _name = 'product.variation.wizard'
    _description = 'Sale Variation'
    
        
    partner_id = fields.Many2one('res.partner', 'Partner')
   
    
    @api.multi
    def action_open_window(self,context=None):
        """
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: the ID or list of IDs if we want more than one

            @return:
        """
        
        #self.env.context.update({'search_default_group_year':1,'search_default_group_month':1,'search_default_group_client':1}) 
    
        self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('sale.product.variation.gaph', 'graph'))
        view_res2 = self.env.cr.fetchone()[0]
        self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('sale.product.variation.tree', 'tree'))
        view_res = self.env.cr.fetchone()[0]        
        
        domain = []
                                           
        if (self.partner_id):
            domain.append(('partner_id','=',self.partner_id.id)) 
        
        return {
            'name': _('SALE VARIATION'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'product.variation.price',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'views': [(view_res,'tree'), (view_res2,'graph')],
            'view_id': False,
            'context': {'search_default_group_year':1,'search_default_group_month':1,'search_default_group_client':1},
            
        }





# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
