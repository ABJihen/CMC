# -*- coding: utf-8 -*-
##############################################################################
#
#    Odoo, Open Source Management Solution
#
#    Copyright (c) 2009-2016 Noviat nv/sa (www.noviat.com).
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
from openerp import models, api
from openerp.osv import fields, osv
from openerp.tools.translate import _
from openerp import fields as fields2
from openerp.exceptions import except_orm, Warning, RedirectWarning

import openerp.addons.decimal_precision as dp

class account_bank_statement_line(osv.osv):
    _inherit = "account.bank.statement.line"
    _order = "op_number"

    @api.one
    def _get_cumulative_balance(self):
        total = self.statement_id.balance_start
        lines = self.statement_id.line_ids.sorted(key=lambda r: r.op_number).filtered(lambda l:l.date <= self.date)
        if lines:
            for line in lines:
                total += line.amount
                if line.id == self.id:
                    break
            self.cumulative_balance = total