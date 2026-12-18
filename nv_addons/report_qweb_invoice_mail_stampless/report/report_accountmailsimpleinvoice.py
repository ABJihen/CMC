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
from openerp.tools import amount_to_text
from openerp.tools.amount_to_text import amount_to_text_fr

class account_mail_simple_invoice(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(account_mail_simple_invoice, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'remise':self._remise,
            'amount_to_text_fr':amount_to_text_fr,       
            'decimal':self._decimal,
            'get_cachet_img':self._get_cachet_img,
            'get_mail_header_img':self._get_mail_header_img,
            'get_mail_footer_img':self._get_mail_footer_img,
            'sub_amount_currency':self._sub_amount_currency,
        })

    def _get_cachet_img(self,object):
        company=object.company_id
        cachet_img=False
        if(company.header_image):
            cachet_img=company.header_image.search([('name','=','cachet_invoice')])
        return cachet_img
    def _get_mail_header_img(self,object):
        company=object.company_id
        img=False
        if(company.header_image):
            img=company.header_image.search([('name','=','header_invoice_mail')])
        return img
    def _get_mail_footer_img(self,object):
        company=object.company_id
        img=False
        if(company.header_image):
            img=company.header_image.search([('name','=','footer_invoice_mail')])
        return img

    def _remise(self,invoice_id):
        self.cr.execute('select discount, sum(price_unit * quantity) from account_invoice_line where discount>0.0 and account_invoice_line.invoice_id = %s group by discount',(invoice_id,)
        ),      
        
        return self.cr.fetchall() 


    def _decimal(self, field):
        res=str(field)
        if ',' in str(field):
            res = str(field).replace(',','.')
        list = res.split('.')
        start_word = int(list[0])
        end_word = int(list[1])
        if end_word == 0:
            res = start_word
        else :
            res = field
        return str(res).replace('.',',')
        
    def _sub_amount_currency(self, invoice_id, price_unit, product_qty): 
        sub_amount= price_unit * product_qty
        invoice= self.pool.get('account.invoice').browse(self.cr, self.uid,invoice_id)      
        amount=sub_amount * invoice.sale_rate
        return amount

class report_account_mail_simple_invoice(osv.AbstractModel):
    _name = 'report.report_qweb_invoice_mail_stampless.report_accountmailsimpleinvoice'
    _inherit = 'report.abstract_report'
    _template = 'report_qweb_invoice_mail_stampless.report_accountmailsimpleinvoice'
    _wrapped_report_class = account_mail_simple_invoice
 
 
