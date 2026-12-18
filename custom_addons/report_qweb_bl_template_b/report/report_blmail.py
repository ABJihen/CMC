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

class blmail(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(blmail, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'amount_to_text_fr':amount_to_text_fr,       
            'decimal':self._decimal,

        })

   
  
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

        
        return amount
class report_blmail(osv.AbstractModel):
    _name = 'report.report_qweb_bl_template_b.report_blmail'
    _inherit = 'report.abstract_report'
    _template = 'report_qweb_bl_template_b.report_blmail'
    _wrapped_report_class = blmail
 
 
