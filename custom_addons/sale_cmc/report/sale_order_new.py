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

from openerp.report import report_sxw


class order_new(report_sxw.rml_parse):
    _inherit = "order"
    
    def __init__(self, cr, uid, name, context=None):
        super(order_new, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time, 
            'show_discount':self._show_discount,
            'letterSpacing':self._letterSpacing,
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

    def _show_discount(self, uid, context=None):
        cr = self.cr
        try: 
            group_id = self.pool.get('ir.model.data').get_object_reference(cr, uid, 'sale', 'group_discount_per_so_line')[1]
        except:
            return False
        return group_id in [x.id for x in self.pool.get('res.users').browse(cr, uid, uid, context=context).groups_id]
    
    def _letterSpacing(self, field):
        spaced = ''
        for index in range(len(field)):
            if index == 20:
                spaced += '%s  ' % (field[index])                
            else:
                spaced += '%s' % (field[index])
        return spaced
report_sxw.report_sxw('report.sale.order.new', 'sale.order', 'addons/sale_cmc/report/sale_order_new.rml', parser=order_new)


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

