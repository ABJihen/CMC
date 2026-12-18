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

class report_slipapproved(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(report_slipapproved, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_datefrom':self._get_datefrom,
            'get_dateto':self._get_dateto,
            'get_invoice': self.get_invoice,
            'get_approving': self._get_approving,
           

        })   

    def _get_dateto(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''

    def _get_datefrom(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''
      
    def _get_approving(self, data):
        if data.get('form', False) and data['form'].get('approving', False):
            return data['form']['approving'][1]
        return ''
    
    def get_invoice(self,data):
        res={}
        i=0
        
        if (self._get_approving(data)):
	    slip_ids=self.pool.get('invoice.slip').search(self.cr,self.uid,[('date_slip','<=',self._get_dateto(data)),('date_slip','>=',self._get_datefrom(data)),('state','=','approved'),('recepie_id.name','=',self._get_approving(data))])
        
        elif (self._get_dateto(data)) and (self._get_dateto(data)):
            slip_ids=self.pool.get('invoice.slip').search(self.cr,self.uid,[('date_slip','<=',self._get_dateto(data)),('date_slip','>=',self._get_datefrom(data)),('state','=','approved')])
        
        else:
            slip_ids=self.pool.get('invoice.slip').search(self.cr,self.uid,[('state','=','approved')])        
      
        if slip_ids: 
	     
            self.cr.execute( "select inv_slip.invoice_id from invoice_slip_rel inv_slip, invoice_slip ins where ins.id=inv_slip.invoice_slip_id and ins.state='approved' and inv_slip.invoice_slip_id in %s ",(tuple(slip_ids),)),
            invoice_ids = [x[0] for x in self.cr.fetchall()]
            
            
            for invoice in self.pool.get('account.invoice').browse(self.cr,self.uid,invoice_ids,context=None):
                
                total_ht=invoice.cc_amount_untaxed
                total=invoice.cc_amount_total
                total_tax=invoice.cc_amount_tax
                code_supplier= invoice.partner_id.ref
                number=invoice.supplier_invoice_number
                date=invoice.date_invoice
                date_sent=invoice.date_sent
                analytic_account = invoice.analytic_account
                obs=invoice.comment
                res[i]=(invoice.invoice_slip_ids.slip_invoice_num,code_supplier,number,date,date_sent,analytic_account,total_ht,total_tax,total,obs)
                i=i+1
        
        return res        
        
    

    

class report_product_qty_by_categ(osv.AbstractModel):
    _name = 'report.accounting_third.report_slipapproved'
    _inherit = 'report.abstract_report'
    _template = 'accounting_third.report_slipapproved'
    _wrapped_report_class = report_slipapproved


 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: 
