# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _

import logging
_log = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time


class sale_office_order(models.Model):
    _name = "sale.office.order"
    _inherit = ["sale.office.order"]

    
    assigned_to_so = fields.Boolean(string="Assigned to sale order")


class sale_order(models.Model):
    _inherit = "sale.order"
    
    
    def create(self, cr, uid, vals, context=None):
        #_log.info('CREATE')
        '''vals['plan_id'] = False
            if not vals.has_key('name'):
                vals['name'] = this.name and (str(this.name)+'*') or "*"
            if not vals.has_key('code'):
                vals['code'] = this.code and (str(this.code)+'*') or "*"'''

        return super(sale_order, self).create(cr, uid, vals, context=context)

    
    def write(self, cr, uid, ids, vals, context=None, check=True, update_check=True):
        office_obj=self.pool.get('sale.office.order')
        this = self.browse(cr, uid, ids[0], context=context)
        if this:
            #_log.info('WRITE THIS: %s', this.office_order_number)
            this.office_order_number.update({'assigned_to_so': False})
        if vals.has_key('office_order_number'):
            #_log.info('WRITE NUMBER: %s', vals['office_order_number'])
            office_order=office_obj.browse(cr, uid, vals['office_order_number'])
            #_log.info('WRITE NUMBER: %s', office_order)
            office_order.update({'assigned_to_so': True})
            
        
        return super(sale_order, self).write(cr, uid, ids, vals, context=context)



class report_office_order(models.Model):
    _name = "report.office.order"
    _description = "CMC Statistics"
    _auto = False
    
    
    #def search(self, cr, uid, args, offset=0, limit=None, order=None,
            #context=None, count=False):
        #if not context:
            #context = {}
        #return super(report_category_turnover, self).search(cr, uid, args, offset, limit, order, context=context, count=count)
        
    date = fields.Datetime('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'),('02','February'),('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    time = fields.Char('Time', size=128, readonly=True)
    hour = fields.Char('Hour', size=128, readonly=True)
    partner_id =fields.Many2one('res.partner')
    name = fields.Char('name',  size=128, readonly=True)
    order_date = fields.Date('Date Order', readonly=True)

    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_office_order')
        cr.execute("""
            CREATE OR REPLACE view report_office_order AS (
                SELECT
                        min(o.id) as id,
                        o.create_date as date,
                        o.order_number as name,
                        o.order_date as order_date,
                        o.partner_id as partner_id,
                        EXTRACT(YEAR FROM o.create_date)::text as year,
                        to_char(date_trunc('day',o.create_date), 'MM') as month,
                        to_char(date_trunc('day',o.create_date), 'YYYY-MM-DD') as day,
                        to_char(date_trunc('hour',o.create_date), 'HH24:MI:SS') as hour,
                        to_char(o.create_date::time, 'HH24:MI:SS') as time
                FROM sale_office_order o
                GROUP BY o.create_date, o.order_date, o.partner_id,o.order_number
                ORDER BY o.create_date
                        
               )
        """)


       
                 
    
                
