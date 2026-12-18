# -*- coding: utf-8 -*-

from datetime import date, timedelta, datetime
from dateutil.relativedelta import relativedelta
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp
import logging
_logger = logging.getLogger(__name__)
# class transit_cmc(models.Model):
#     _name = 'transit_cmc.transit_cmc'

#     name = fields.Char()


class margin_report_wizard(models.TransientModel):

    _name = 'margin.report.wizard'
    
    @api.one
    @api.depends('year')
    def _compute_date(self):
        _logger.info("start: %s", datetime(self.year-1,1,1))
        self.date_from=datetime(self.year-1, 1, 1)
        self.date_to=datetime(self.year,12,31)


    date_from = fields.Date(compute='_compute_date', string="Start Date")
    date_to = fields.Date(compute='_compute_date', string="End Date")
    company = fields.Selection([
                                ('CMC','CMC'),
                                ('CMCN', 'CMC NEGOCE'),
                                ('SOVEPACN','SOVEPAC NEGOCE'),
                                ('SFEI','SFEI'),
                                ('ALL','TOUTES')], default='ALL')
    sp_filter=fields.Selection([
                                ('CUSTOMER','CLIENT'),
                                ('SUPPLIER', 'FOURNISSEUR'),
                                ('CLASS','CLASSE'),
                                ('CATEGORY','CATEGORIE'),
                                ('SALESMAN','COMMERCIAL'),
                                ('AREA','ZONE')], default='CUSTOMER')
    year=fields.Selection([(num , str(num)) for num in range(2020, (datetime.now().year)+1)],'Year',default=2020)
    
        


    @api.multi
    def print_report(self):
        self.ensure_one()
        ctx = self._context.copy()
        return {'type': 'ir.actions.report.xml',
                    'report_name': 'report.margin.xls'}
       

    @api.multi
    def xls_export(self):
        self.ensure_one()
        return self.print_report()
            
       
