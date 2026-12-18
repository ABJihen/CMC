# -*- coding: utf-8 -*-

from openerp import api, fields, models, _
import datetime
import logging
_logger = logging.getLogger(__name__)



class sale_declaration(models.Model):
    _name = 'sale.declaration'
    _inherit='sale.declaration'
    
    
    def name_get(self, cr, uid, ids, context=None):
        if isinstance(ids, (list, tuple)) and not len(ids):
            return []
        if isinstance(ids, (long, int)):
            ids = [ids]
        reads = self.read(cr, uid, ids, ['year','num_declaration'], context=context)
        #_logger.info('reads: %s', reads)
        res = []
        for record in reads:
            name = record['num_declaration']
            if record['year']:
                name = str(record['year'])+' / '+str(name)
            res.append((record['id'], name))
        return res

    def get_year(self):
    
        return str(datetime.datetime.now().year)
        
    year = fields.Char('Year',required=True, default=get_year)
    
    

