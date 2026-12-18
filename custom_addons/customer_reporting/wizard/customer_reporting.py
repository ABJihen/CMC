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
import openerp.addons.decimal_precision as dp

class customer_statement(models.TransientModel):
    _name='customer.statement'
    _description='Customer Statement'

    partner_id=fields.Many2one('res.partner',string='Partner')
    category_id=fields.Many2many('res.partner.category',id1='partner_id',id2='category_id',string='Tags')
    exl_inc=fields.Selection([('yes','Yes (Exclude)'),('no','No (Include)')],string='Exclude Tags')
    from_date=fields.Date(string='From Date')
    to_date=fields.Date(string='To Date', default=fields.Date.context_today)
    state_id=fields.Many2one('res.country.state',string='Region')
    actif=fields.Selection([('yes','Actif'),('no','Inactif')],string='Actif')


    @api.multi
    def action_open_window(self): 
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('customer.balance.form', 'form'))
        view_res3 = self._cr.fetchone()[0]
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('customer.balance.graph', 'graph'))
        view_res2 = self._cr.fetchone()[0]
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('customer.balance.tree', 'tree'))
        view_res = self._cr.fetchone()[0]
        domain=[]     
        if(self.from_date): 
            domain.append(('date','>=',self.from_date))
        if(self.to_date): 
            domain.append(('date','<=',self.to_date))    
        if(self.partner_id):      
            domain.append(('partner_id','=',self.partner_id.id))  
        if(self.state_id):
            domain.append(('state_id','=',self.state_id.id)) 
        if(self.category_id):
            res_obj = self.env['res.partner']
            partner_ids=res_obj.search([('category_id','in',self.category_id.ids)])
            if(self.exl_inc):
                if(self.exl_inc=='yes'):
                    domain.append(('partner_id','not in',partner_ids.ids))
                else:
                    domain.append(('partner_id','in',partner_ids.ids))
            else:
                domain.append(('partner_id','in',partner_ids.ids))

        if (self.actif):
            if(self.actif=='yes'):
                domain.append(('partner_id.active','=',True))
            else:
                domain.append(('partner_id.active','=',False))

    
        return {
            'name': _('Customer Statement'),
            'view_type':'form',
            'view_mode':'tree,graph,form',
            'res_model':'customer.balance',
            'type':'ir.actions.act_window',
            'domain': domain,
            'views': [(view_res,'tree'),(view_res2,'graph'),(view_res3,'form')],
            'view_id':False,
            'search_view_id':False,
        }
 
    @api.v7
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['from_date', 'to_date', 'state_id'], context=context)[0]
        used_context = self._build_contexts(cr, uid, ids, data, context=context)
        data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report(cr, uid, ids, data, context=context)
     
    @api.v7 
    def _build_contexts(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['from_date'] = 'from_date' in data['form'] and data['form']['from_date'] or False
        result['to_date'] = 'to_date' in data['form'] and data['form']['to_date'] or False
        result['state_id'] = 'state_id' in data['form'] and data['form']['state_id'] or False
        return result
    
    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['from_date', 'to_date' ,'state_id'])[0])
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'customer_reporting.customer_statement_region',
            'datas': data,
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
            'model': 'account.invoice',
            'form': data,
        }

        return {
                    'type': 'ir.actions.report.xml',
                    'report_name': 'balanceXLS',
                    'datas': datas,
                }

class supplier_statement(models.TransientModel):
    _name='supplier.statement'
    _description='Supplier Statement'

    partner_id=fields.Many2one('res.partner',string='Partner')
    category_id=fields.Many2many('res.partner.category',id1='partner_id',id2='category_id',string='Tags')
    exl_inc=fields.Selection([('yes','Yes (Exclude)'),('no','No (Include)')],string='Exclude Tags')
    from_date=fields.Date(string='From Date')
    to_date=fields.Date(string='To Date', default=fields.Date.context_today)
    state_id=fields.Many2one('res.country.state',string='Region')

    @api.multi
    def action_open_window(self): 
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('supplier.balance.form', 'form'))
        view_res3 = self._cr.fetchone()[0]
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('supplier.balance.tree', 'tree'))
        view_res = self._cr.fetchone()[0]
        domain=[]     
        if(self.from_date): 
            domain.append(('date','>=',self.from_date))
        if(self.to_date): 
            domain.append(('date','<=',self.to_date))    
        if(self.partner_id):      
            domain.append(('partner_id','=',self.partner_id.id))
 
    
        return {
            'name': _('Customer Statement'),
            'view_type':'form',
            'view_mode':'tree,form',
            'res_model':'supplier.balance',
            'type':'ir.actions.act_window',
            'domain': domain,
            'views': [(view_res,'tree'),(view_res3,'form')],
            'view_id':False,
            'search_view_id':False,
        }
        
class customer_unpaid_invoice(models.TransientModel):
    _name='customer.unpaid.invoice'
    _description='Customer Unpaid Invoice'

    partner_id=fields.Many2one('res.partner',string='Partner')
    from_date=fields.Date(string='From Date')
    to_date=fields.Date(string='To Date', default=fields.Date.context_today)

    @api.multi
    def action_open_window(self):
        domain=[]
        #domain=[('type','in',('out_invoice','out_refund','receipt','sale')),('state','in',('open','confirmed','posted','unpaid')),'|',('debit','!=',0),('credit','!=',0)]
        if(self.from_date): 
            domain.append(('date','>=',self.from_date))
        if(self.to_date): 
            domain.append(('date','<=',self.to_date))    
        if(self.partner_id):      
            domain.append(('partner_id','=',self.partner_id.id))  


        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('balance.invoice.unpaid.form', 'form'))
        view_res2 = self._cr.fetchone()[0]
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('balance.invoice.unpaid.tree', 'tree'))
        view_res = self._cr.fetchone()[0]
        return {
            'name': _('Customer Unpaid Invoice'),
            'view_type':'form',
            "view_mode":'tree,form',
            'res_model':'balance.invoice.unpaid',
            'type':'ir.actions.act_window',
            'domain': domain,
            'views': [(view_res,'tree'),(view_res2,'form')],
            'view_id':False,
            'search_view_id':False,
        }

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
