## -*- coding: utf-8 -*-

from openerp import models, exceptions,fields, osv, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import osv
from openerp.tools.float_utils import float_compare, float_round
from openerp.tools import DEFAULT_SERVER_DATETIME_FORMAT, DEFAULT_SERVER_DATE_FORMAT
import openerp

import time
from openerp import SUPERUSER_ID
from openerp import _
import logging
_logger = logging.getLogger(__name__)

from openerp.exceptions import except_orm, Warning, RedirectWarning



class stock_picking(models.Model):
    _inherit = "stock.picking"    
    _order = "id desc"
    

    def _create_backorder(self, cr, uid, picking, backorder_moves=[], context=None):
        #_logger.info('create_backorder')
        # Move all non-done lines into a new backorder picking. If the key 'do_only_split' is given in the context, then move all lines not in context.get('split', []) instead of all non-done lines.

        if not backorder_moves:
            backorder_moves = picking.move_lines
        backorder_move_ids = [x.id for x in backorder_moves if x.state not in ('done', 'cancel')]
        if 'do_only_split' in context and context['do_only_split']:
            backorder_move_ids = [x.id for x in backorder_moves if x.id not in context.get('split', [])]

        if backorder_move_ids:
            backorder_id = self.copy(cr, uid, picking.id, {
                'name': '/',
                'move_lines': [],
                'pack_operation_ids': [],
                'backorder_id': picking.id,
                'date_delivery': False,
                'date_invoice': False,
                'over_credit': False,
                'over_ca_n1': False,
                'over_ca':False,
            })
            backorder = self.browse(cr, uid, backorder_id, context=context)
            self.message_post(cr, uid, picking.id, body=_("Back order <em>%s</em> <b>created</b>.") % (backorder.name), context=context)
            move_obj = self.pool.get("stock.move")
            move_obj.write(cr, uid, backorder_move_ids, {'picking_id': backorder_id}, context=context)
            #_logger.info('_create_backorder: %s', picking.date_delivery)
            #if picking.date_delivery:
                #self.write(cr, uid, [picking.id], {'date_done': picking.date_delivery}, context=context)
            self.write(cr, uid, [picking.id], {'date_done': time.strftime(DEFAULT_SERVER_DATETIME_FORMAT)}, context=context)
            self.action_confirm(cr, uid, [backorder_id], context=context)

            if picking.picking_type_code=='outgoing' and picking.internal_number == '/' and ('return' not in picking.name  and  'retour' not in picking.name):
                sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.out.number')
                self.write(cr, uid, [picking.id], {'name':sequence,
                                                    'internal_number':picking.name}, context=context)
                self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })

            if picking.picking_type_code=='outgoing' and picking.internal_number == '/' and ('return' in picking.name  or 'retour' in picking.name):
                sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.out.return.number')
                self.write(cr, uid, [picking.id], {'name':sequence,
                                                     'internal_number':picking.name}, context=context)
                self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })

            if picking.picking_type_code=='incoming' and picking.internal_number == '/' and ('return' not in picking.name  and  'retour' not in picking.name):
                sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.in.number')
                self.write(cr, uid, [picking.id], {'name':sequence,
                                                     'internal_number':picking.name}, context=context)
                self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })

            if picking.picking_type_code=='incoming' and picking.internal_number == '/' and ('return' in picking.name  and  'retour' in picking.name):
                sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.in.return.number')
                self.write(cr, uid, [picking.id], {'name':sequence,
                                                     'internal_number':picking.name}, context=context)
                self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })
            return backorder_id
        return False


