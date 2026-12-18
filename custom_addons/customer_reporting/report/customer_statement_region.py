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
from openerp.osv import osv
from openerp.report import report_sxw

class customer_statement_region(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(customer_statement_region, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_balance_partner': self._get_balance_partner,
            'get_balance_state': self._get_balance_state,             
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'get_state_id':self._get_state_id,
        })
    
    def _get_start_date(self, data):
        if data.get('form', False) and data['form'].get('from_date', False):
            return data['form']['from_date']
        return ''

    def _get_end_date(self, data):
        if data.get('form', False) and data['form'].get('to_date', False):
            return data['form']['to_date']
        return '' 

    def _get_state_id(self, data):
        if data.get('form', False) and data['form'].get('state_id', False):
            return data['form']['state_id'][1]
        return '' 
        
    def _get_balance_partner(self, data):           
        self.cr.execute( "select s.name, p.name, (select COALESCE(sum(debit),0)), (select COALESCE(sum(credit),0)) from customer_balance c, res_country_state s, res_partner p where s.id = c.state_id and c.partner_id = p.id and c.date <= %s group by p.name, s.name",(self._get_end_date(data),)),
        return self.cr.fetchall()

    def _get_balance_state(self, data):           
        self.cr.execute( "select s.name, (select COALESCE(sum(debit),0)), (select COALESCE(sum(credit),0)) from customer_balance c, res_country_state s where s.id = c.state_id and c.date <= %s group by s.name",(self._get_end_date(data),)),
        return self.cr.fetchall()

class report_customer_statement_region(osv.AbstractModel):
    _name = 'report.customer_reporting.customer_statement_region'
    _inherit = 'report.abstract_report'
    _template = 'customer_reporting.customer_statement_region'
    _wrapped_report_class = customer_statement_region
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: 