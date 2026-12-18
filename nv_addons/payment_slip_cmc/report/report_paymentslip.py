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

class payment_slip(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(payment_slip, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'get_titres': self.get_titres,
        })

    def get_titres(self, object, level=0):
        result = []
        env = api.Environment(self.cr, 1, {})

        for line in object.voucher_ids: 
            for credit in line.line_cr_ids: 
                if credit.amount > 0 and credit.state=='posted' and credit.transit_titre_id:                  
                    inv=env['account.invoice'].search([('move_id','=',credit.move_line_id.move_id.id)])
                    
                    amount_eur=''
                    amount_tnd=''
                    if 'EUR' in credit.voucher_id.journal_id.display_name:
                        amount_eur=credit.amount
                        if inv:
                            amount_tnd=credit.amount*inv.sale_rate
                    if 'TND' in credit.voucher_id.journal_id.display_name:
                        if inv:
                            amount_eur=credit.amount/inv.sale_rate
                        amount_tnd=credit.amount
                                  
                    #_logger.info('EUR :%s', amount_eur)    
                    #_logger.info('TND :%s', amount_tnd)    
                    res={
                            'titre':credit.transit_titre_id.name, 
                            'invoice': credit.move_line_id.move_id.name, 
                            'amount': credit.amount_inv_original, 
                            'appured_amount': amount_eur, 
                            'cc_appured_amount': amount_tnd
                    }              
                    
                    result.append(res)
        #_logger.info('result: %s',result)
        return result


class report_paymentslip(osv.AbstractModel):
    _name = 'report.customer_portfolio_cmc.report_paymentslip'
    _inherit = 'report.abstract_report'
    _template = 'customer_portfolio_cmc.report_paymentslip'
    _wrapped_report_class = payment_slip

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
