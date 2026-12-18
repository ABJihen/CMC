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

class bl_list(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(bl_list, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({         
            'time': time,
            'totalbl' : self._totalbl,
            'get_param':self._get_param,
        }) 

    def _totalbl(self, objs):    
        total=0.0
        
        for pick in objs:   
            if pick.partner_id.resident == 'N':
                total=pick.amount_total+total
            else:
                devise=pick.invoice_id.sale_rate
                
                total =(pick.amount_total*devise)+total
        return total



    def _get_param(self):   
        
        parameter_obj = self.pool.get('ir.config_parameter')
        param = parameter_obj.get_param(self.cr, self.uid, 'region.listbl', default=None, context=None)
        if param=='True':
            res=True
        else:
            res=False
        return res
    
    
     
report_sxw.report_sxw('report.stock.bl.list','stock.picking','addons/stock_cmc/report/bl_list.rml',parser=bl_list,)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:


