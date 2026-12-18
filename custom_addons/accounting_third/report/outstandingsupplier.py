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

class report_outstandingsupplier(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(report_outstandingsupplier, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_datefrom':self._get_datefrom,
            'get_dateto':self._get_dateto,
            'get_outstanding_local':self.get_outstanding_local,
            'get_outstanding_local_total':self.get_outstanding_local_total,
            'get_outstanding_external':self.get_outstanding_external,
            'get_outstanding_external_total':self.get_outstanding_external_total,

        })   

    def _get_dateto(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''

    def _get_datefrom(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''

      
    def get_outstanding_local(self,data):
        result={}
        self.cr.execute( 'select report.partner_id as id, rp.name as name, sum(amount_approved) as amount_approved,sum(amount_not_approved) as amount_not_approved,'
                         ' sum(amount_oustanding) as amount_oustanding,sum(amount_paiement) as amount_paiement, report.year as year from report_outsanding_supplier_local report, res_partner rp'
                         ' where report.date >= %s and report.date <= %s and report.partner_id=rp.id group by report.partner_id, rp.name, report.year',(self._get_datefrom(data),self._get_dateto(data)))
        return  self.cr.fetchall()

    def get_outstanding_local_total(self,data):
        result={}
        self.cr.execute( 'select sum(amount_approved) as amount_approved,sum(amount_not_approved) as amount_not_approved,'
                         ' sum(amount_oustanding) as amount_oustanding,sum(amount_paiement) as amount_paiement, report.year as year from report_outsanding_supplier_local report, res_partner rp'
                         ' where report.date >= %s and report.date <= %s and report.partner_id=rp.id group by report.year',(self._get_datefrom(data),self._get_dateto(data)))
        return  self.cr.fetchall()
    def get_outstanding_external(self,data):
        result={}
        self.cr.execute( 'select report.partner_id as id, rp.name as name, sum(amount_approved) as amount_approved,sum(amount_not_approved) as amount_not_approved,'
                         ' sum(amount_oustanding) as amount_oustanding,sum(amount_paiement) as amount_paiement, report.year as year from report_outsanding_supplier_external report, res_partner rp'
                         ' where report.date >= %s and report.date <= %s and report.partner_id=rp.id group by report.partner_id, rp.name, report.year',(self._get_datefrom(data),self._get_dateto(data)))
        return  self.cr.fetchall()

    def get_outstanding_external_total(self,data):
        result={}
        self.cr.execute( 'select sum(amount_approved) as amount_approved,sum(amount_not_approved) as amount_not_approved,'
                         ' sum(amount_oustanding) as amount_oustanding,sum(amount_paiement) as amount_paiement, report.year as year from report_outsanding_supplier_external report, res_partner rp'
                         ' where report.date >= %s and report.date <= %s and report.partner_id=rp.id group by report.year',(self._get_datefrom(data),self._get_dateto(data)))
        return  self.cr.fetchall()


    

class report_outstanding_supplier(osv.AbstractModel):
    _name = 'report.accounting_third.report_outstandingsupplier'
    _inherit = 'report.abstract_report'
    _template = 'accounting_third.report_outstandingsupplier'
    _wrapped_report_class = report_outstandingsupplier


 

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: 
