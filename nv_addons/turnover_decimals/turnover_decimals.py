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
import openerp.addons.decimal_precision as dp



class report_category_turnover(models.Model):
    _name = "report.category.turnover"
    _inherit = "report.category.turnover"
    _auto = False
    
    cc_turnover = fields.Float('CC Turnover', required=True, digits=dp.get_precision('Account'))


class report_invoice_refund(models.Model):
    _name = "report.invoice.refund"
    _inherit = "report.invoice.refund"
    _auto = False
    
    cc_amount_total = fields.Float('cc_amount_total',readonly=True, digits=dp.get_precision('Account'))
    

class report_month_turnover(models.Model):
    _name = "report.month.turnover"
    _inherit = "report.month.turnover"
    _auto = False
    
    cc_turnover = fields.Float('Company Currency Turnover',readonly=True, digits=dp.get_precision('Account'))
        

class report_salesman_turnover(models.Model):
    _name = "report.salesman.turnover"
    _inherit = "report.salesman.turnover"
    _auto = False
    
    cc_turnover = fields.Float('CC Turnover', required=True, digits=dp.get_precision('Account'))

# vue union report turnover salesmen to display the null turnover
class report_salesman_categ_turnover_null(models.Model):
    
    _name = "report.salesman.categ.turnover.null"
    _inherit = "report.salesman.categ.turnover.null"
    _auto = False
     
    cc_turnover = fields.Float('CC Turnover', required=True, digits=dp.get_precision('Account'))
    
class report_salesman_user_categ_turnover_null(models.Model):
    
    _name = "report.salesman.user.categ.turnover.null"
    _inherit = "report.salesman.user.categ.turnover.null"
    _auto = False
     
    cc_turnover = fields.Float('CC Turnover', required=True, digits=dp.get_precision('Account'))
    
            
class report_pickings_turnover(models.Model):
    
    _name = "report.pickings.turnover"
    _inherit = "report.pickings.turnover"
    _auto = False
     
    
    cc_total=fields.Float('Amount (TND)', digits=dp.get_precision('Account'))   



    
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
