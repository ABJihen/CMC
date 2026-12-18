# -*- coding: utf-8 -*-
##############################################################################
#
#    Odoo, Open Source Management Solution
#
#    Copyright (c) 2009-2016 Noviat nv/sa (www.noviat.com).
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

from openerp.report import report_sxw
from openerp import models
from openerp.tools.translate import translate

from datetime import datetime
import logging
_logger = logging.getLogger(__name__)


class cash_payment(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(cash_payment, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'get_company_data': self._get_company_data,
            'getLines': self._lines_get,
            #'get_partner_data': self._get_partner_data,
            
        })
        self.context = context
        py_file = __name__.split('openerp.')[1].replace('.', '/') + '.py'
        self._ir_translation_name = py_file

    def _(self, src, lang):
        return translate(
            self.cr, self._ir_translation_name, 'code', lang, src) or src

    def set_context(self, objects, datas, ids, report_type=None):
        p_obj = self.pool['account.bank.statement']
        #self.open_moves = datas['open_moves']
        self.cpy = self.pool['res.company'].browse(
            self.cr, self.uid, datas['company_id'], context=self.context)
        self.report_date = datetime.strptime(
            datas['report_date'], '%Y-%m-%d').date()
        self.localcontext.update({
            'report_date':  datas['report_date'],
            'company': self.cpy,
        })
        # Use the default invoice address of the partner
        #new_objects = []
        for o in objects:
            
            '''c_id = p_obj.address_get(
                self.cr, self.uid, [o.id], ['invoice'])['invoice']
            invoice_contact = p_obj.browse(
                self.cr, self.uid, c_id)
            new_objects.append(invoice_contact)'''
        super(cash_payment, self).set_context(
            objects, datas, ids, report_type=report_type)

    def _get_company_data(self):
        """
        Support is added for companies not subject to VAT via the
        'registry_number' field.
        Cf. l10n_be_partner for an example on how to add this field
        to res.partner
        """
        cpy = self.cpy
        p = cpy.partner_id
        res = '<b>' + p.name
        if p.title:
            res += ' ' + p.title.name
        res += '</b><br/>' + self._get_address(p)
        if p.vat:
            res += '<br/>' + self._format_vat(p.vat)
        elif hasattr(p, 'registry_number') and p.registry_number:
            res += '<br/>' + p.registry_number
        if cpy.company_registry:
            res += '<br/>' + cpy.company_registry
        return res

    '''def _get_partner_data(self, p):
        p_cpy = p.commercial_partner_id
        res = '<b>' + p_cpy.name
        if p_cpy.title:
            res += ' ' + p_cpy.title.name
        res += '</b>'
        if p.parent_id and not p.is_company:
            res += '<br/>' + self._("Attn.", p.lang) + ' '
            if p.title:
                res += p.title.name + ' '
            res += p.name
        res += '<br/>' + self._get_address(p)
        return res

    def _get_address(self, p):
        res = ''
        if p.street:
            res += p.street + '<br/>'
        if p.street2:
            res += p.street2 + '<br/>'
        if p.zip:
            cityline = p.zip + ' '
        else:
            cityline = ''
        if p.city:
            cityline += p.city
        if cityline:
            res += cityline
        if p.country_id:
            res += '<br/>' + p.country_id.name
        return res'''

    def _lines_get(self, cash):
        #_logger.info('objects :%s', cash)
        cr = self.cr
        uid = self.uid
        cash_obj = self.pool['account.bank.statement.line']
        
        lines = []
        for line in sorted((cash.line_ids), key=lambda r: r['op_number']):
            #_logger.info('lines :%s', line)
            line1 = {
                'date': line.date,
                'number': line.op_number,                                
                'description': line.name if line.name else '',
                'name': line.partner_id.name if line.partner_id else '',
                'debit': line.amount if line.amount > 0 else 0.0,
                'credit': line.amount if line.amount < 0 else 0.0,
                'amount': line.cumulative_balance,
            }  
            lines.append(line1)
            
    
        totals = []
        tot = {
                
                'amount_start': 0,
                'amount_end': 1,
            }  
        totals.append(tot)
        
        '''for currency in currencies:
            lines_currency = filter(
                lambda x: x['currency'] == currency, lines)
            total_amount = reduce(
                lambda x, y: x + y,
                [x['amount'] for x in lines_currency])
            total_paid = reduce(
                lambda x, y: x + y,
                [x['amount_paid'] for x in lines_currency])
            total_residual = reduce(
                lambda x, y: x + y,
                [x['amount_residual'] for x in lines_currency])
            total_overdue = reduce(
                lambda x, y: x + y,
                [x['od'] and x['amount_residual']
                    or 0.0 for x in lines_currency])
            totals.append({
                'currency': currency,
                'total_amount': total_amount,
                'total_paid': total_paid,
                'total_residual': total_residual,
                'total_overdue': total_overdue
            })
            
        

        return {'lines': lines, 'totals': totals}'''
        
        return {'lines': lines, 'amount_start': cash.balance_start ,'amount_end': cash.balance_end}

    
    
    '''def _message(self, p):
        cr = self.cr
        uid = self.uid
        cpy = self.cpy
        cpy_obj = self.pool['res.company']
        user_obj = self.pool['res.users']
        message = cpy_obj.read(
            cr, uid, [cpy.id], ['overdue_msg'],
            context={'lang': p.lang})[0]['overdue_msg']
        user_signature = user_obj.browse(
            cr, uid, uid, self.context).signature or ''
        if message:
            message = message % {
                'partner_name': p.name,
                'date': self.report_date,
                'company_name': cpy.name,
                'user_signature': user_signature,
            }
        return message

    def _format_vat(self, vat):
        vat = vat or ''
        vat = vat.replace(' ', '').upper()
        if vat[0:2] == 'BE':
            vat = vat[0:2] + ' ' + '.'.join([vat[2:6], vat[6:9], vat[9:12]])
        return vat

    def _banks_get(self, company, count):
        # returns the first x banks (x = count)
        banks = filter(lambda x: x.footer, company.bank_ids)
        banks = banks[:count]
        bank_data = []
        for bank in banks:
            if bank.state == 'iban':
                bank_data.append(
                    'IBAN:' + bank.acc_number + ' BIC:' + bank.bank_bic)
            else:
                bank_data.append(bank.acc_number)
        return ' | '.join(bank_data)
'''


