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
from openerp.osv import osv
from openerp.report import report_sxw

class stock_value_category(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(stock_value_category, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'get_aiguille': self.get_aiguille,
            'get_pieces': self._get_pieces,
            'get_colles': self._get_colles,
            'get_repassage': self._get_repassage,
            'get_gerber': self._get_gerber,
            'get_doublure': self._get_doublure,
            'get_fourniture': self._get_fourniture,
            'get_machine': self._get_machine,
            'get_emballage': self._get_emballage,            
            
        })   

    def get_aiguille(self):    
        total=0.0
        price=0.0
        parameter_obj = self.pool.get('ir.config_parameter')
        categ_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.aiguille', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(categ_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
    
    def _get_pieces(self):
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        piece_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.piece', default=None, context=None)
        accessoire_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.accessoire', default=None, context=None)
        detacheur_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.detacheur', default=None, context=None)
        huile_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.huile', default=None, context=None)
        bombe_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.bombe', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, ['|','|','|','|',('parent_id','child_of', int(piece_id)),('parent_id','child_of', int(accessoire_id)),('parent_id','child_of', int(detacheur_id)),('parent_id','child_of', int(huile_id)),('parent_id','child_of', int(bombe_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
    
    def _get_colles(self):  
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        teinture_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.teinture', default=None, context=None)
        colle_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.colle', default=None, context=None)
        solvant_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.solvant', default=None, context=None)        
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, ['|','|',('parent_id','child_of', int(teinture_id)),('parent_id','child_of', int(colle_id)),('parent_id','child_of', int(solvant_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
       

    def _get_repassage(self):
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        repassage_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.repassage', default=None, context=None)
        thermocollage_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.thermocolage', default=None, context=None)        
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, ['|',('parent_id','child_of', int(repassage_id)),('parent_id','child_of', int(thermocollage_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
    
    def _get_gerber(self):
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        gerber_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.gerber', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(gerber_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
    
    
    
    def _get_fourniture(self): 
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        fourniture_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.fourniture', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(fourniture_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
    
    def _get_doublure(self):  
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        doublure_id = parameter_obj.get_param(self.cr, self.uid, 'id.categ.doublure', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(doublure_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
    
    def _get_machine(self):
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        machine_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.machine', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(machine_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total
    
    
    def _get_emballage(self): 
        total=0.0
        price=0.0    
        parameter_obj = self.pool.get('ir.config_parameter')
        emballage_id = parameter_obj.get_param(self.cr, self.uid, 'id.class.emballage', default=None, context=None)
        categ_obj=self.pool.get('product.category') 
        categ_ids = categ_obj.search(self.cr, self.uid, [('parent_id','child_of', int(emballage_id))], context=None) 
        product_obj=self.pool.get('product.product') 
        product_ids= product_obj.search(self.cr, self.uid, [('product_tmpl_id.categ_id','in',categ_ids)])
        for product in product_obj.browse(self.cr, self.uid, product_ids):
            if product.product_tmpl_id.standard_price>0.0 and product.product_tmpl_id.qty_available>0.0:
                price=product.product_tmpl_id.qty_available*product.product_tmpl_id.standard_price
                total=total+price
        return total

class report_stock_value_category(osv.AbstractModel):
    _name = 'report.stock_reporting.stock_value_category'
    _inherit = 'report.abstract_report'
    _template = 'stock_reporting.stock_value_category'
    _wrapped_report_class = stock_value_category
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: