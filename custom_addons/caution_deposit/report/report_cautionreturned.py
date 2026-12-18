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


class caution_returned_print(report_sxw.rml_parse):
   

    def __init__(self, cr, uid, name, context):
        super(caution_returned_print, self).__init__(cr, uid, name, context=context)       
        self.localcontext.update({
            'time': time, 
            'get_caution_year': self._get_caution_year,
            'get_year': self._get_year,
            'get_caution_type': self._get_caution_type,
            'get_caution_current_year': self._get_caution_current_year,
            'get_bank': self._get_bank,
            'get_caution_bank': self._get_caution_bank,
            'get_count_bank': self._get_count_bank,
            'get_caution_pool': self._get_caution_pool,
            'get_caution_total_pool': self._get_caution_total_pool,
            'get_caution_total_bank': self._get_caution_total_bank,
            'get_caution_total_current_year': self._get_caution_total_current_year,
            'get_caution_total_year': self._get_caution_total_year,
        })     

    def _get_year(self):    
        self.cr.execute( "select extract('year' from current_date)-1"),
        res = int(self.cr.fetchone()[0] or 0.0)
        return res

    def _get_bank(self):       
        self.cr.execute( "select distinct b.bank_name from caution_deposit c, res_partner_bank b where c.bank=b.id"),
        return self.cr.fetchall()       
 
    def _get_count_bank(self):       
        self.cr.execute( "select count(distinct b.bank_name) from caution_deposit c, res_partner_bank b where c.bank=b.id"),
        res = int(self.cr.fetchone()[0] or 0.0)
        return res
        
    def _get_caution_type(self):       
        self.cr.execute( "select t.name from caution_deposit_type t"),
        return self.cr.fetchall()
        
    def _get_caution_year(self):       
        self.cr.execute( "select t.name, sum(c.amount) from caution_deposit c, caution_deposit_type t where c.type=t.id and (select extract('year' from open_date)) = (select extract('year' from current_date)-1) and c.state='returned' group by t.name"),
        return self.cr.fetchall()

    def _get_caution_current_year(self):       
        self.cr.execute( "select t.name, sum(c.amount) from caution_deposit c, caution_deposit_type t where c.type=t.id and (select extract('year' from open_date)) = (select extract('year' from current_date)) and (select extract('month' from open_date)) < (select extract('month' from current_date)) and c.state='returned' group by t.name"),
        return self.cr.fetchall()

    def _get_caution_bank(self):       
        self.cr.execute( "select t.name, sum(c.amount), b.bank_name from caution_deposit c, caution_deposit_type t, res_partner_bank b where c.type=t.id and c.bank=b.id and (select extract('year' from open_date)) = (select extract('year' from current_date)) and (select extract('month' from open_date)) = (select extract('month' from current_date)) and c.state='returned' group by t.name, b.bank_name"),
        return self.cr.fetchall()

    def _get_caution_pool(self):       
        self.cr.execute( "select t.name, sum(c.amount) from caution_deposit c, caution_deposit_type t where c.type=t.id and (select extract('year' from open_date)) = (select extract('year' from current_date)) and (select extract('month' from open_date)) = (select extract('month' from current_date)) and c.state='returned' group by t.name"),
        return self.cr.fetchall()
       
    def _get_caution_total_year(self):       
        self.cr.execute( "select sum(c.amount) from caution_deposit c where (select extract('year' from open_date)) = (select extract('year' from current_date)-1) and c.state='returned'"),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res  

    def _get_caution_total_current_year(self):       
        self.cr.execute( "select sum(c.amount) from caution_deposit c where (select extract('year' from open_date)) = (select extract('year' from current_date)) and (select extract('month' from open_date)) < (select extract('month' from current_date)) and c.state='returned'"),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res  
        
    def _get_caution_total_pool(self):       
        self.cr.execute( "select sum(c.amount) from caution_deposit c where (select extract('year' from open_date)) = (select extract('year' from current_date)) and (select extract('month' from open_date)) = (select extract('month' from current_date)) and c.state='returned'"),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res     
        
    def _get_caution_total_bank(self):       
        self.cr.execute( "select sum(c.amount), b.bank_name from caution_deposit c, res_partner_bank b where c.bank=b.id and (select extract('year' from open_date)) = (select extract('year' from current_date)) and (select extract('month' from open_date)) = (select extract('month' from current_date)) and c.state='returned' group by b.bank_name"),
        return self.cr.fetchall()
        
class report_caution_returned_print(osv.AbstractModel):
    _name = 'report.caution_deposit.report_cautionreturned'
    _inherit = 'report.abstract_report'
    _template = 'caution_deposit.report_cautionreturned'
    _wrapped_report_class = caution_returned_print