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

class report_productqtybycateg(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(report_productqtybycateg, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_classe':self._get_classe,
            'get_categ':self._get_categ,
            'get_qty_categ': self.get_qty_categ,
            'decimal':self._decimal,

        })   

    def _get_categ(self, data):
        if data.get('form', False) and data['form'].get('categ_id', False):
            return data['form']['categ_id']
        return ''


    def _get_classe(self, data):
        if data.get('form', False) and data['form'].get('classe', False):
            return data['form']['classe']
        return ''         
        
    def get_qty_categ(self, data):
        res={}
        i=0
        if (self._get_categ(data)):
            categ_ids=self.pool.get('product.category').search(self.cr,self.uid,[('id','=',self._get_categ(data)[0]),('type','=','normal')],order="parent_left ASC")
        elif (self._get_classe(data)):
            categ_ids=self.pool.get('product.category').search(self.cr,self.uid,[('parent_id','child_of',self._get_classe(data)[0]),('type','=','normal')],order="parent_left ASC")
        else:
            categ_ids=self.pool.get('product.category').search(self.cr,self.uid,[('type','=','normal')],order="parent_left ASC")        
        for categ in self.pool.get('product.category').browse(self.cr,self.uid,categ_ids, context=None):
            qty=0
            product_ids=self.pool.get('product.product').search(self.cr,self.uid,[('categ_id','=',categ.id)],context=None)
            for product in self.pool.get('product.product').browse(self.cr,self.uid,product_ids,context=None):
                qty=qty+product.qty_available
            if qty>0:
                res[i]=(categ.complete_name,qty)
                i=i+1
        return res

    def _decimal(self, field):
        res=str(field)
        if ',' in str(field):
            res = str(field).replace(',','.')
        list = res.split('.')
        start_word = int(list[0])
        end_word = int(list[1])
        if end_word == 0:
            res = start_word
        else :
            res = field
        return str(res).replace('.',',')        


class report_product_qty_by_categ(osv.AbstractModel):
    _name = 'report.stock_reporting.report_productqtybycateg'
    _inherit = 'report.abstract_report'
    _template = 'stock_reporting.report_productqtybycateg'
    _wrapped_report_class = report_productqtybycateg


 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: