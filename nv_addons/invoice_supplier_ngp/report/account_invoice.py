## -*- coding: utf-8 -*-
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

from openerp.osv import osv
from openerp.report import report_sxw
from openerp import models, fields, api, _



import logging
_logger = logging.getLogger(__name__)

class account_invoice(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(account_invoice, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'get_ngp': self.get_ngp,
        })

    def get_ngp(self, object, level=0):
        result = []
        env = api.Environment(self.cr, 1, {})

        for line in object.invoice_line: 
            
            flag=0
            for r in result:
                if r['ngp'] == line.product_id.code_ngp:
                    r['qty'] += line.quantity
                    r['price'] +=line.price_subtotal
                    flag=1
            if flag==0:
                #_logger.info('categorie :%s', line.product_id.default_code)
                #_logger.info('categorie :%s', line.product_id.product_tmpl_id.categ_id.id)
                position=env['code.ngp'].search([('categ_id','=', line.product_id.categ_id.id)], limit=1)
                #_logger.info('position :%s', position)
                if position:
                    #_logger.info('position :%s', position.name)
                    res={'ngp':line.product_id.code_ngp, 'classe':position.name, 'qty':line.quantity, 'uos': line.uos_id.name, 'price':line.price_subtotal}
                else:
                    res={'ngp':line.product_id.code_ngp, 'classe':'', 'qty':line.quantity, 'uos': line.uos_id.name, 'price':line.price_subtotal}
        
                result.append(res)
        return result


class report_accountinvoicengp(osv.AbstractModel):
    _name = 'report.invoice_supplier_ngp.report_accountinvoicengp'
    _inherit = 'report.abstract_report'
    _template = 'invoice_supplier_ngp.report_accountinvoicengp'
    _wrapped_report_class = account_invoice

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
