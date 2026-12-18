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

import datetime
import time
from openerp.report import report_sxw
from openerp.osv import osv
from openerp import pooler

class turnover_special_category(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(turnover_special_category, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_aiguille': self._get_aiguille,
            'get_pieces': self._get_pieces,
            'get_colles': self._get_colles,
            'get_repassage': self._get_repassage,
            'get_gerber': self._get_gerber,
            'get_machine': self._get_machine,
            'get_emballage': self._get_emballage,
            'get_doublure': self._get_doublure, 
            'get_fourniture': self._get_fourniture,
            'get_service': self._get_service,
            'get_mois': self._get_mois,
            'get_thermocollage': self._get_thermocollage,
            
            
        })
            
    def _get_mois(self):    
        self.cr.execute( "select extract('month' from current_date)-1"),
        res = float(self.cr.fetchone()[0] or 0.0)
        mois=''
        if res==1:
            mois ='Janvier'
        if res==2:
            mois ='Fevrier'
        if res==3:
            mois ='Mars'
        if res==4:
            mois ='Avril'
        if res==5:
            mois ='Mai'
        if res==6:
            mois ='Juin'
        if res==7:
            mois ='Juillet'
        if res==8:
            mois ='Aout'
        if res==9:
            mois ='Septembre'
        if res==10:
            mois ='Octobre'
        if res==11:
            mois ='Novenbre'
        if res==12:
            mois ='Decembre'    
        return mois  

    
    
    def _get_aiguille(self):   
        
        parameter_obj = self.pool.get('ir.config_parameter')
        categ_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.aiguille', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(categ_id))], context=None)
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
        
        
    def _get_pieces(self):    
        parameter_obj = self.pool.get('ir.config_parameter')
        piece_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.piece', default=None, context=None)
        accessoire_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.accessoire', default=None, context=None)
        detacheur_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.detacheur', default=None, context=None)
        huile_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.huile', default=None, context=None)
        bombe_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.bombe', default=None, context=None)
        eclairage_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.eclairage', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, ['|','|','|','|','|',('parent_id','child_of', int(eclairage_id)),('parent_id','child_of', int(piece_id)),('parent_id','child_of', int(accessoire_id)),('parent_id','child_of', int(detacheur_id)),('parent_id','child_of', int(huile_id)),('parent_id','child_of', int(bombe_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
        
     
    
    def _get_gerber(self):  
        parameter_obj = self.pool.get('ir.config_parameter')
        gerber_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.gerber', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(gerber_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute("select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
            self.cr.execute("select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
       
    
    def _get_colles(self): 
        parameter_obj = self.pool.get('ir.config_parameter')
        teinture_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.teinture', default=None, context=None)
        colle_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.colle', default=None, context=None)
        solvant_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.solvant', default=None, context=None)
        
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, ['|','|',('parent_id','child_of', int(teinture_id)),('parent_id','child_of', int(colle_id)),('parent_id','child_of', int(solvant_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        else:     
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
        
    
       
    def _get_repassage(self):    
        parameter_obj = self.pool.get('ir.config_parameter')
        repassage_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.repassage', default=None, context=None)
        thermocollage_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.thermocolage', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, ['|',('parent_id','child_of', int(repassage_id)),('parent_id','child_of', int(thermocollage_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
        
    def _get_thermocollage(self):    
        parameter_obj = self.pool.get('ir.config_parameter')
        thermocollage_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.thermocolage', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(thermocollage_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()    
   
    def _get_doublure(self):    
        parameter_obj = self.pool.get('ir.config_parameter')
        doublure_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.doublure', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(doublure_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
        
    
       
    def _get_fourniture(self):    
        parameter_obj = self.pool.get('ir.config_parameter')
        fourniture_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.fourniture', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(fourniture_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
    
    
    def _get_machine(self):  
        parameter_obj = self.pool.get('ir.config_parameter')
        machine_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.machine', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(machine_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
	    self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
       
    
    def _get_emballage(self):  
        parameter_obj = self.pool.get('ir.config_parameter')
        emballage_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.emballage', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(emballage_id))], context=None) 
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = 12 and r.year::integer = (select extract('year' from current_date)-1)",(tuple(categ_ids),)),
        else:
	        self.cr.execute( "select sum(r.cc_turnover),sum(r.turnover)  from report_category_turnover r where r.categ_id in %s and r.month::integer = (select extract('month' from current_date)-1) and r.year::integer = (select extract('year' from current_date))",(tuple(categ_ids),)),
        return self.cr.fetchall()
        
   
   
    def _get_service(self):
        self.cr.execute( "select extract('month' from current_date)"),
        res = float(self.cr.fetchone()[0] or 0.0)
        if res==1:
            self.cr.execute("select sum(l.subtotal * l.sale_rate), sum(l.subtotal) FROM line_invoice_refund l WHERE l.product_id is null and l.type in ('out_invoice','out_refund') and (to_char(date_trunc('day',l.date), 'MM'))::integer = 12 and (to_char(date_trunc('day',l.date), 'YYYY'))::integer = (select extract('year' from current_date)-1)"),        
        else:
            self.cr.execute("select sum(l.subtotal * l.sale_rate), sum(l.subtotal) FROM line_invoice_refund l WHERE l.product_id is null and l.type in ('out_invoice','out_refund') and (to_char(date_trunc('day',l.date), 'MM'))::integer = (select extract('month' from current_date)-1) and (to_char(date_trunc('day',l.date), 'YYYY'))::integer = (select extract('year' from current_date))"),
        return self.cr.fetchall()                  

    


class report_turnover_special_category(osv.AbstractModel):
    _name = 'report.accounting_reporting.report_turnoverspecial_category'
    _inherit = 'report.abstract_report'
    _template = 'accounting_reporting.report_turnoverspecial_category'
    _wrapped_report_class = turnover_special_category


 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:


