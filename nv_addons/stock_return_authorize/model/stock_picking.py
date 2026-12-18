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

from datetime import datetime
from openerp import models, tools, fields, api, _
from openerp.osv import osv
from openerp.exceptions import except_orm, Warning, RedirectWarning
from datetime import datetime
from openerp.tools import DEFAULT_SERVER_DATE_FORMAT, DEFAULT_SERVER_DATETIME_FORMAT

import logging

_logger = logging.getLogger(__name__)




class stock_picking(osv.osv):
    _inherit = ['stock.picking']
    
        
    auth_return=fields.Boolean('Authorize the return ?',track_visibility='onchange', default=False)
   
    
    @api.multi    
    def reverse_transfer(self):
        current_month = datetime.now().month
        if self.picking_type_code=='outgoing' and not self.auth_return:
            month = datetime.strptime(self.date_done, DEFAULT_SERVER_DATETIME_FORMAT).month            
            if current_month != month:
                raise except_orm(_('Return blocked!'), _('Can not confirm a return picking !\nPlease contact your director !'))
        action = self.env.ref('stock.act_stock_return_picking').read()[0]

        return action
    
    @api.multi    
    def action_autoriser_ret(self):
        """ Changes picking state to assigned.
        @return: True
        """
        self.write({'auth_return': True})
        return True 
    
    
    
 

       
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
