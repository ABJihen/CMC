# -*- coding: utf-8 -*-
##############################################################################
#
#    Copyright (C) 2014 Agile Business Group sagl
#    (<http://www.agilebg.com>)
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as published
#    by the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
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

from openerp.osv import fields,osv,orm

class stock_incoterms(osv.osv):
    _name = "stock.incoterms"
    _description = "Incoterms"
    _inherit = "stock.incoterms"
    
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            name = d.get('name','')
            code = d.get('code',False)
            if code:
                name = '[%s] %s' % (code,name)
            return (d['id'], name)

        result = []
        for incoterm in self.browse(cr, user, ids, context=context):
            mydict = {
                      'id': incoterm.id,
                      'name': incoterm.name,
                      'code': incoterm.code,
                      }
            result.append(_name_get(mydict))
        return result


class stock_picking(orm.Model):
    _inherit = "stock.picking"

    #
    # def _state_get(self, cr, uid, ids, field_name, arg, context=None):
    #     '''The state of a picking depends on the state of its related stock.move
    #         draft: the picking has no line or any one of the lines is draft
    #         done, draft, cancel: all lines are done / draft / cancel
    #         confirmed, waiting, assigned, partially_available depends on move_type (all at once or partial)
    #     '''
    #     res = {}
    #     for pick in self.browse(cr, uid, ids, context=context):
    #         if (not pick.move_lines) or any([x.state == 'draft' for x in pick.move_lines]):
    #             res[pick.id] = 'draft'
    #             continue
    #         if all([x.state == 'cancel' for x in pick.move_lines]):
    #             res[pick.id] = 'cancel'
    #             continue
    #         if all([x.state in ('cancel', 'done') for x in pick.move_lines]):
    #             res[pick.id] = 'done'
    #             continue
    #
    #         order = {'confirmed': 0, 'waiting': 1, 'assigned': 2}
    #         order_inv = {0: 'confirmed', 1: 'waiting', 2: 'assigned'}
    #         lst = [order[x.state] for x in pick.move_lines if x.state not in ('cancel', 'done')]
    #         if pick.move_type == 'one':
    #             res[pick.id] = order_inv[min(lst)]
    #         else:
    #             #we are in the case of partial delivery, so if all move are assigned, picking
    #             #should be assign too, else if one of the move is assigned, or partially available, picking should be
    #             #in partially available state, otherwise, picking is in waiting or confirmed state
    #             res[pick.id] = order_inv[max(lst)]
    #             if not all(x == 2 for x in lst):
    #                 if any(x == 2 for x in lst):
    #                     res[pick.id] = 'partially_available'
    #                 else:
    #                     #if all moves aren't assigned, check if we have one product partially available
    #                     for move in pick.move_lines:
    #                         if move.partially_available:
    #                             res[pick.id] = 'partially_available'
    #                             break
    #     return res

    # def _get_pickings(self, cr, uid, ids, context=None):
    #     res = set()
    #     for move in self.browse(cr, uid, ids, context=context):
    #         if move.picking_id:
    #             res.add(move.picking_id.id)
    #     return list(res)

    #columns
    _columns = {
        'incoterm': fields.many2one(
            'stock.incoterms',
            'Incoterm',
            help="International Commercial Terms are a series of predefined"
            "commercial terms used in international transactions."
        ),
        'provenance': fields.char('Provenance'),
        'origine': fields.char('Origine'),
        # 'state': fields.function(_state_get, type="selection", copy=False,
        #     store={
        #         'stock.picking': (lambda self, cr, uid, ids, ctx: ids, ['move_type'], 20),
        #         'stock.move': (_get_pickings, ['state', 'picking_id', 'partially_available'], 20)},
        #     selection=[
        #         ('draft', 'Draft'),
        #         ('cancel', 'Cancelled'),
        #         ('waiting', 'Waiting Another Operation'),
        #         ('confirmed', 'Waiting Availability'),
        #         ('partially_available', 'Partially Available'),
        #         ('assigned', 'Ready to Transfer'),
        #         ('done', 'Transferred'),
        #         ], string='Status', readonly=True, select=True, track_visibility='onchange',
        #     help="""
        #         * Draft: not confirmed yet and will not be scheduled until confirmed\n
        #         * Waiting Another Operation: waiting for another move to proceed before it becomes automatically available (e.g. in Make-To-Order flows)\n
        #         * Waiting Availability: still waiting for the availability of products\n
        #         * Partially Available: some products are available and reserved\n
        #         * Ready to Transfer: products reserved, simply waiting for confirmation.\n
        #         * Transferred: has been processed, can't be modified or cancelled anymore\n
        #         * Cancelled: has been cancelled, can't be confirmed anymore"""
        # ),
    }

    def _prepare_invoice_group(
            self, cr, uid, picking,
            partner, invoice, context=None):
        invoice_vals = super(stock_picking, self)._prepare_invoice_group(
            cr, uid, picking, partner, invoice, context)
        if picking.incoterm:
            invoice_vals['incoterm'] = picking.incoterm.id
        if picking.provenance:
            invoice_vals['provenance'] = picking.provenance
        if picking.origine:
            invoice_vals['origine'] = picking.origine   
        return invoice_vals

    def _prepare_invoice(
            self, cr, uid, picking,
            partner, inv_type, journal_id, context=None):
        invoice_vals = super(stock_picking, self)._prepare_invoice(
            cr, uid, picking, partner, inv_type, journal_id, context=context)
        if picking.incoterm:
            invoice_vals['incoterm'] = picking.incoterm.id
        if picking.provenance:
            invoice_vals['provenance'] = picking.provenance
        if picking.origine:
            invoice_vals['origine'] = picking.origine
        return invoice_vals
