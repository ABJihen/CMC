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




class account_move(osv.osv):
    _name = "account.move"
    _inherit = ['mail.thread','account.move']
    
    valid=fields.Boolean('Validate ?',track_visibility='onchange', default=False)
    cancel=fields.Boolean('Cancel ?',track_visibility='onchange', default=False)
    state= fields.Selection(
              [('draft','Unposted'), ('posted','Posted')], 'Status',
              required=True, readonly=True, copy=False,track_visibility='onchange', 
              help='All manually created new journal entries are usually in the status \'Unposted\', '
                   'but you can set the option to skip that status on the related journal. '
                   'In that case, they will behave as journal entries automatically created by the '
                   'system on document validation (invoices, bank statements...) and will be created '
                   'in \'Posted\' status.')

    
    @api.multi
    def button_validate(self):
        self.valid=True
        return super(account_move, self).button_validate()
    
    @api.multi
    def button_cancel(self):
        self.cancel=True
        return super(account_move, self).button_cancel()
    
      
class account_move_line(osv.osv):
    _name = "account.move.line"
    _inherit = ['mail.thread','account.move.line']

    

class account_bank_statement(osv.osv):
    _inherit = ['account.bank.statement']
    
    draft=fields.Boolean('Draft ?',track_visibility='onchange', default=False)
    state= fields.Selection([('draft', 'New'),
                                   ('open','Open'), # used by cash statements
                                   ('confirm', 'Closed')],
                                   'Status', required=True, readonly="1",track_visibility='onchange', 
                                   copy=False,
                                   help='When new statement is created the status will be \'Draft\'.\n')
    
    @api.multi
    def button_draft(self):
        self.draft=True
        self.state = 'draft'
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
