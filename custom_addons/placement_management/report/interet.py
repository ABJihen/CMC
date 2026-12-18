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

class report_interet_placement(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(report_interet_placement, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_period_id':self._get_period_id,
            'get_tmm':self._get_tmm,
            'get_type_placement': self._get_type_placement,
            'get_interet_placement':self.get_interet_placement,
            'get_date_stop_of_period_id':self._get_date_stop_of_period_id,
            'get_date_start_of_period_id':self._get_date_start_of_period_id,
        })   

    def _get_period_id(self, data):
        if data.get('form', False) and data['form'].get('period_id', False):
            return data['form']['period_id'][1]
        return ''

    
    
    def _get_date_start_of_period_id(self,data):
        if data.get('form', False) and data['form'].get('period_id', False):
            date= self.pool.get('account.period').browse(self.cr,self.uid,data['form']['period_id'][0]).date_start
            return date
        return ''      
    
    def _get_date_stop_of_period_id(self,data):
        if data.get('form', False) and data['form'].get('period_id', False):
            date= self.pool.get('account.period').browse(self.cr,self.uid,data['form']['period_id'][0]).date_stop
            return date
        return
    
    def _get_tmm(self, data):
        if data.get('form', False) and data['form'].get('tmm', False):
            return data['form']['tmm']
        return ''  
    
    def _get_type_placement(self, data):
        if data.get('form', False) and data['form'].get('type_placement', False):
            return data['form']['type_placement'][1]
        return ''
      
    def get_interet_placement(self,data):
        res={}
        i=0

        placement_ids=self.pool.get('placement').search(self.cr,self.uid,[('type_placement.type_placement','=',self._get_type_placement(data)),('date_end','>=',self._get_date_start_of_period_id(data)),('date_end','<=',self._get_date_stop_of_period_id(data)),('state','=','validate')])
        print placement_ids,'hsdajhjkhsdjkz'
        for placement in self.pool.get('placement').browse(self.cr,self.uid,placement_ids, context=None):
                
            type_placement=placement.type_placement.type_placement
            amount=placement.amount
            date=placement.date
            rate= placement.rate
            day=placement.day
            theoretical_interet_brut = placement.theoretical_interet_brut
            theoretical_interet_net= placement.theoretical_interet_net
            received_interet_brut=placement.received_interet_brut
            received_interet_net=placement.received_interet_net
            received_rate=placement.received_rate
            rate_month=placement.rate_month
            ecart_net=placement.ecart_net
            ecart_brut=placement.ecart_brut
            ecart_rate=placement.ecart_rate
            bank=placement.bank.bank_name
            res[i]=(amount,date,day,rate,theoretical_interet_brut,theoretical_interet_net,rate_month,received_interet_brut,received_interet_net,received_rate,ecart_brut,ecart_net,ecart_rate,bank)
            i=i+1
        return res        
        
    
class report_report_interet_placement(osv.AbstractModel):
    _name = 'report.placement_management.report_interet_placement'
    _inherit = 'report.abstract_report'
    _template = 'placement_management.report_interet_placement'
    _wrapped_report_class = report_interet_placement


 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: 
 
 
 
