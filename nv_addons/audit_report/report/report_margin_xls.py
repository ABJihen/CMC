# -*- encoding: utf-8 -*-
##############################################################################
#
#    Odoo, Open Source Management Solution
#    Copyright (c) 2014-2015 Acysos S.L. (http://acysos.com)
#    All Rights Reserved.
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
from dateutil.relativedelta import relativedelta

from openerp import  tools, _, models, api
from openerp.addons.decimal_precision import decimal_precision as dp
from openerp import  fields
from openerp.exceptions import ValidationError
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.report import report_sxw

import logging
_logger = logging.getLogger(__name__)


       
        
class report_margin(report_sxw.rml_parse):
    
    
    

    def __init__(self, cr, uid, name, context):
        if context is None:
            context = {}
        super(report_margin, self).__init__(
            cr, uid, name, context=context)
        self.context = context
        self.localcontext.update({
            'formatLang_zero2blank': self.formatLang_zero2blank,
        })
        
    

    def set_context(self, wiz, data, ids, report_type=None):
        #_logger.info('SET CONTEXT')
        self.env = api.Environment(self.cr, self.uid, self.context)
       
        digits = self.env['decimal.precision'].precision_get('Account')
        
       

        date_start=wiz.date_from
        date_end=wiz.date_to
        
        #_logger.info('WIZARD : %s - %s',date_start, date_end)
        
        title= 'Rapport Operations de production Du ' + datetime.datetime.strptime(date_start,"%Y-%m-%d").strftime("%d-%m-%Y") +' Au ' +datetime.datetime.strptime(date_end,"%Y-%m-%d").strftime("%d-%m-%Y")
        sheet1= 'CA par Classe'
        sheet2= 'CA par Company'
        sheet3= 'Bases'
        #_logger.info('TITLES : %s - %s ',title, title_short )
        report_other = {
            'type': 'open_items',
            'title':  title,
            'sheet1': sheet1,
            'sheet2': sheet2,
            'sheet3': sheet3}

        
        # CASE statement on due date since standard Odoo accounting
        # allows to change the date_maturity in the accounting entries
        # on confirmed invoices (when using the account_cancel module).
        # The CASE statement gives accounting entries priority
        # over the invoice field.
        
        
        query_start=(
            "SELECT name from res_partner where name like '%CMC%'"
             )
        

        #_logger.info('QUERY: %s',query_start)
        reports = [report_other]
        #_logger.info('reports: %s',reports)

        for report in reports:
            query = query_start 
            '''if report['type'] != 'open_items':
                query = query % report['type']'''
            self.cr.execute(query)
            lines = self.cr.dictfetchall()
            partners = []
            
            if lines:
                p_map = map(
                    lambda x: {
                        'name':         x['name']                      
                        },
                    lines)
                for p in p_map:
                    partners.append(p)
                              
                report.update({'partners': sorted(partners, key=lambda partner: partner['name'])})
                #_logger.info('report: %s',report)
                
                    
                    
              
            
        #_logger.info('reports: %s',reports)
        reports = filter(lambda x: x.get('partners'), reports)
        if not reports:
            raise except_orm(
                _('No Data Available'),
                _('No records found for your selection!'))
            
        report_info = _('All Entries')
        report_date = fields.Datetime.context_timestamp(wiz, datetime.datetime.now())
        self.localcontext.update({
            'report_info': report_info,
            'report_date': report_date,
            'reports': reports,
        })
        super(report_margin, self).set_context(
            wiz, data, ids, report_type=report_type)

    def formatLang_zero2blank(self, value, digits=None, date=False,
                              date_time=False, grouping=True, monetary=False,
                              dp=False, currency_obj=False):
        if isinstance(value, (float, int)) and not value:
            return ''
        else:
            return super(report_margin, self).formatLang(
                value, digits=digits, date=date, date_time=date_time,
                grouping=grouping, monetary=monetary, dp=dp,
                currency_obj=currency_obj)


