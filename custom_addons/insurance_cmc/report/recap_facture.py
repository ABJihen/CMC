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

from openerp.tools.translate import _
from openerp.report import report_sxw
from openerp.tools import amount_to_text
from openerp.tools.amount_to_text import amount_to_text_fr

class recap_facture(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context=None):
        super(recap_facture, self).__init__(cr, uid, name, context=context)
        self.account_ids = []
        self.localcontext.update( {
            'time': time,
            'lines': self.lines,
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'get_resident':self._get_resident,
            'total': self.total,
            'total_regl':self.total_regl,
            'total_balance':self.total_balance,
            
        })

    
    def _get_start_date(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''


    def _get_end_date(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''
    
    def _get_resident(self, data):
        if data.get('form', False) and data['form'].get('resident', False):
            return data['form']['resident']
        return ''
    

    def lines(self, data):
        if self._get_resident(data):
            self.cr.execute( "select sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.amount_total ELSE commercial_balance.amount_total END), sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.commercial_residual ELSE commercial_balance.commercial_residual END), res_partner.name, res_partner.risk_insurance_code, res_partner.id from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and  commercial_balance.amount_total>0 and res_partner.insured='O' and res_partner.resident = %s  and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and commercial_balance.state in ('open','paid') group by res_partner.name, res_partner.risk_insurance_code, res_partner.id ORDER BY res_partner.risk_insurance_code ASC ",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
        else:
            self.cr.execute( "select sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.amount_total ELSE commercial_balance.amount_total END), sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.commercial_residual ELSE commercial_balance.commercial_residual END), res_partner.name, res_partner.risk_insurance_code, res_partner.id from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and  commercial_balance.amount_total>0 and res_partner.insured='O' and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and commercial_balance.state in ('open','paid') group by res_partner.name, res_partner.risk_insurance_code, res_partner.id ORDER BY res_partner.risk_insurance_code ASC ",(self._get_start_date(data),self._get_end_date(data))),
        return self.cr.fetchall()
        
    def total(self, data):        
        if self._get_resident(data):
            self.cr.execute( "select sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.amount_total ELSE commercial_balance.amount_total END) from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and res_partner.insured='O' and res_partner.resident = %s  and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and commercial_balance.state in ('open','paid')",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
        else:
            self.cr.execute(
                "select sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.amount_total ELSE commercial_balance.amount_total END) from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and res_partner.insured='O' and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and commercial_balance.state in ('open','paid')",
                (self._get_start_date(data), self._get_end_date(data))),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def total_regl(self, data):        
        if self._get_resident(data):
            self.cr.execute( "select (sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.amount_total ELSE commercial_balance.amount_total END)-sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.commercial_residual ELSE commercial_balance.commercial_residual END)) from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and res_partner.insured='O' and res_partner.resident = %s  and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and  commercial_balance.state in ('paid','open')",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
        else:
            self.cr.execute(
                "select (sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.amount_total ELSE commercial_balance.amount_total END)-sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.commercial_residual ELSE commercial_balance.commercial_residual END)) from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and res_partner.insured='O' and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and  commercial_balance.state in ('paid','open')",
                (self._get_start_date(data), self._get_end_date(data))),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def total_balance(self, data):        
        if self._get_resident(data):
            self.cr.execute( "select sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.commercial_residual ELSE commercial_balance.commercial_residual END) from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and res_partner.insured='O' and res_partner.resident = %s  and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and commercial_balance.state in ('open','paid')",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
        else:
            self.cr.execute(
                "select sum(CASE WHEN commercial_balance.type = 'out_refund' THEN -commercial_balance.commercial_residual ELSE commercial_balance.commercial_residual END) from commercial_balance, res_partner  where  commercial_balance.partner_id = res_partner.id and res_partner.insured='O' and commercial_balance.date>= %s and commercial_balance.date<= %s and commercial_balance.type in ('out_invoice', 'out_refund') and commercial_balance.state in ('open','paid')",
                (self._get_start_date(data), self._get_end_date(data))),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    

report_sxw.report_sxw('report.recap.facture', 'account.invoice', 'insurance_cmc/report/recap_facture.rml',parser=recap_facture, header="internal")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: