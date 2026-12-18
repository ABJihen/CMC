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

class report_placement(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(report_placement, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_datefrom':self._get_datefrom,
            'get_dateto':self._get_dateto,
            'get_placement': self.get_placement,
            'get_bank': self._get_bank,
            'get_bank_name': self._get_bank_name,
            'get_currency': self._get_currency,
            'get_partner': self._get_partner,
            'get_type_placement': self._get_type_placement,
        })   

    def _get_dateto(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''

    def _get_datefrom(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''
      
    def _get_bank(self, data):
        if data.get('form', False) and data['form'].get('bank', False):
            return data['form']['bank'][0]
        return ''
    
    def _get_bank_name(self, data):
        if data.get('form', False) and data['form'].get('bank', False):
            return data['form']['bank'][1]
        return ''
    
    def _get_currency(self, data):
        if data.get('form', False) and data['form'].get('bank', False):
            currency= self.pool.get('res.partner.bank').browse(self.cr,self.uid,data['form']['bank'][0]).journal_id.currency.name
            return currency
        return ''

    def _get_partner(self, data):
        if data.get('form', False) and data['form'].get('partner_id', False):
            return data['form']['partner_id'][0]
        return ''
    
    def _get_type_placement(self, data):
        if data.get('form', False) and data['form'].get('type_placement', False):
            return data['form']['type_placement'][0]
        return ''
      
    def get_placement(self,data):
        res={}
        i=0

        if (self._get_type_placement(data) and not self._get_partner(data)):
            placement_ids=self.pool.get('placement').search(self.cr,self.uid,[('type_placement','=',self._get_type_placement(data)),('bank','=',self._get_bank(data)),('date','<=',self._get_dateto(data)),('date','>=',self._get_datefrom(data)),('state','=','validate')])

        elif (not self._get_type_placement(data) and self._get_partner(data)):
            placement_ids=self.pool.get('placement').search(self.cr,self.uid,[('partner_id','=',self._get_partner(data)),('bank','=',self._get_bank(data)),('date','<=',self._get_dateto(data)),('date','>=',self._get_datefrom(data)),('state','=','validate')])

        elif (self._get_type_placement(data) and self._get_partner(data)):
            placement_ids=self.pool.get('placement').search(self.cr,self.uid,[('partner_id','=',self._get_partner(data)),('type_placement','=',self._get_type_placement(data)),('bank','=',self._get_bank(data)),('date','<=',self._get_dateto(data)),('date','>=',self._get_datefrom(data)),('state','=','validate')])

        elif not (self._get_type_placement(data)):
            placement_ids=self.pool.get('placement').search(self.cr,self.uid,[('bank','=',self._get_bank(data)),('date','<=',self._get_dateto(data)),('date','>=',self._get_datefrom(data)),('state','=','validate')])
              



        for placement in self.pool.get('placement').browse(self.cr,self.uid,placement_ids, context=None):
            type_placement=placement.type_placement.type_placement
            amount=placement.amount
            date=placement.date
            rate= placement.rate
            day=placement.day
            fall=placement.fall
                
            res[i]=(type_placement,amount,date,rate,day,fall)
            i=i+1
        return res        
        
    
class report_report_placement(osv.AbstractModel):
    _name = 'report.placement_management.report_placement'
    _inherit = 'report.abstract_report'
    _template = 'placement_management.report_placement'
    _wrapped_report_class = report_placement


 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: 
 
