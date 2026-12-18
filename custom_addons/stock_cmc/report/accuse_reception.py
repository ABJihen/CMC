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

class accuse_reception(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(accuse_reception, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({         
            'time': time,
            'countbl' : self._countbl,
        }) 

    def _countbl(self, uid, partner_id, context=None):
        cr = self.cr
        cr.execute("select count(*) from stock_picking where partner_id = %s and date_reprise IS NULL",(partner_id,))
        nbr=  cr.fetchone()[0] 
        return nbr-1
                  
       
     
report_sxw.report_sxw('report.stock.bl.receipt','stock.picking','addons/stock_cmc/report/accuse_reception.rml',parser=accuse_reception, header="external")

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:


