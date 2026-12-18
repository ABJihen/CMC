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

class customer_balance(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(customer_balance, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'total_debit' : self._total_debit,
            'total_credit': self._total_credit,
        })

    def _total_debit(self, uid, objects, context=None):    
        total=0.0
        for line in objects:       
            total=line.debit+total
        return total
    
    def _total_credit(self, uid, objects, context=None):    
        total=0.0
        for line in objects:       
            total=line.credit+total     
        return total

class report_customer_balance(osv.AbstractModel):
    _name = 'report.customer_reporting.customer_balance'
    _inherit = 'report.abstract_report'
    _template = 'customer_reporting.customer_balance'
    _wrapped_report_class = customer_balance
 
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: