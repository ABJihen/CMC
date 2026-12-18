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


class devis_mail_without_product_ref_cmc(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(devis_mail_without_product_ref_cmc, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time, 
            'decimal':self._decimal,
        })

    def _decimal(self, field):
        res=field
        if ',' in str(field):
            number = str(field).replace(',','.')
            list = number.split('.')
            start_word = int(list[0])
            end_word = int(list[1])
            if end_word == 0:
                res = start_word
            else :
                res = field
        return res        

class report_devis_mail_without_product_ref_cmc(osv.AbstractModel):
    _name = 'report.sale_cmc.report_devismailwithoutproductref'
    _inherit = 'report.abstract_report'
    _template = 'sale_cmc.report_devismailwithoutproductref'
    _wrapped_report_class = devis_mail_without_product_ref_cmc

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

