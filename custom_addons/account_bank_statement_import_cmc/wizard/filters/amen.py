# -*- coding: utf-8 -*-
#################################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2012 Julius Network Solutions SARL <contact@julius.fr>
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv
import time
import conversion
from openerp.tools import DEFAULT_SERVER_DATE_FORMAT

def get_data(self, cr, uid, ids, recordlist, data):
    
    account_period_obj = self.pool.get('account.period')
    bank_statements = []
    pointor = 0
    line_cursor = 0
    initial_lines = 26
    total_amount = 0
    bank_statement = {}
    bank_statement_lines = {}
    bank_statement["bank_statement_line"] = {}
        
    for line in recordlist:
        if line_cursor < initial_lines :
            line_cursor += 1
            continue
        if not line[5:13].replace(' ',''):
            line_cursor += 1
            continue
        if line[3:5] == '01':
            line_cursor += 1
            continue
        st_line = {}
        line_name = pointor
        st_line['extra_note'] = ''
        st_line['ref'] = False
        date = conversion.str2date(line[5:13].replace(' ',''))
        st_line['date'] = time.strftime('%Y-%m-%d',time.strptime(date, "%y/%m/%d"))     
        st_line['name'] = line[14:42]
        val_date= conversion.str2date(line[43:51].replace(' ',''))
        st_line['val_date'] = time.strftime('%Y-%m-%d',time.strptime(val_date, "%y/%m/%d"))
           
        amount = 0
        if line[52:67]:
            amount = line[52:67].replace(' ','')
            amount = amount.replace(',','.')
            amount = -float(amount or 0.0)
            st_line['account_id'] = data['payable_id'][0]
        elif line[68:83]:
            amount = line[68:83].replace(' ','')
            amount = amount.replace(',','.')
            amount = float(amount or 0.0)
            st_line['account_id'] = data['receivable_id'][0] 
           
        
        st_line['amount'] = amount
        
        st_line['partner_id'] = False
        
        # check of uniqueness of a field in the data base
        
        check_ids = self.pool.get('account.bank.statement.line').search(cr,uid,[
                    ('name','=',st_line['name']),
                    ('date','=',st_line['date']),
                    ('val_date','=',st_line['val_date']),
                    ('amount','=',amount)
                ])
        if check_ids:
            continue        
        if not check_ids:   
            bank_statement_lines[line_name]=st_line  
        pointor += 1
        total_amount += amount

    # Saving data at month level
    bank_statement['total_amount'] = total_amount
    bank_statement["bank_statement_line"] = bank_statement_lines
    period_id = account_period_obj.search(cr, uid, [
            ('date_start', '<=', time.strftime(DEFAULT_SERVER_DATE_FORMAT, time.strptime(st_line['date'], '%Y-%m-%d'))), 
            ('date_stop', '>=', time.strftime(DEFAULT_SERVER_DATE_FORMAT, time.strptime(st_line['date'], '%Y-%m-%d'))),
        ])
    bank_statement['period_id'] = period_id and period_id[0] or False
    bank_statement['journal_id'] = data['journal_id'][0]
    bank_statements.append(bank_statement)

    return bank_statements

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
 
