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

from openerp.exceptions import  except_orm
from openerp import models, fields, api, _
from datetime import datetime
from dateutil.relativedelta import relativedelta
from openerp.osv import osv
from openerp.tools.translate import _
import logging

_logger = logging.getLogger(__name__)




class purchase_order(osv.osv): 
    _inherit = ['purchase.order']
    
    
    
    
    authorize = fields.Boolean('allow approve', track_visibility='onchange')    
    
    @api.multi    
    def action_approve_authorize(self):
        self.write({'authorize': True})
        return True               
    
    def wkf_approve_order(self):
        parameter_obj = self.env['ir.config_parameter']
        message=''
        nb=0
        nb_days = float(parameter_obj.get_param('nd_days_invoicing'))
        if (nb_days > 0 and self.purchase_type == 1):
            now = datetime.now()
            today = now.strftime("%m-%d-%Y")         
            #_logger.info('nb_days: %s', nb_days)
            receptions = self.env['stock.picking'].search([('partner_id','=',self.partner_id.id),('picking_type_code','=','incoming'),('state','=','done'),('invoice_state','=','2binvoiced')])             
            for reception in receptions:               
                #_logger.info('reception: %s', reception.name)
                #_logger.info('reception: %s', reception.invoice_state)
                #_logger.info('today: %s', datetime.strptime(today, "%m-%d-%Y").date())
                #_logger.info('done: %s', datetime.strptime(reception.date_done, "%Y-%m-%d %H:%M:%S").date())
                delta = datetime.strptime(today, "%m-%d-%Y").date() - datetime.strptime(reception.date_done, "%Y-%m-%d %H:%M:%S").date()
                if float(delta.days) > nb_days:
                    #_logger.info('delta: %s', delta)
                    #_logger.info('delta: %s', float(delta.days))
                    message = message + reception.name + '\n'
                    nb=nb+1
            
            if message != '' and not self.authorize:
                raise osv.except_osv(_('Error!'), _('You have ') + str(nb) +_(' pickings not invoiced for more then ') + str(int(nb_days)) + _(' days: ') + '\n' + message)
        res=super(purchase_order, self).wkf_approve_order()
        return res
    
    @api.model
    def create(self, vals):              
        vals['authorize']=False       
        return super(purchase_order, self).create(vals)
   


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: