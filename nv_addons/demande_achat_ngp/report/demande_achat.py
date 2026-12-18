# -*- coding: utf-8 -*-

from openerp.osv import osv
from openerp.report import report_sxw
from openerp import api
import logging

_logger = logging.getLogger(__name__)


class demande_achat_ngp_parser(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context=None):
        super(demande_achat_ngp_parser, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'get_ngp': self.get_ngp,
        })

    def get_ngp(self, obj):
        result = []
        total = 0.0

        env = api.Environment(self.cr, self.uid, {})

        for line in obj.order_line:

            flag = 0
            for r in result:
                if r['ngp'] == (line.product_id.code_ngp or ''):
                    r['qty'] += line.product_qty or 0.0
                    r['price'] += line.price_subtotal or 0.0
                    flag = 1

            if flag == 0:
                position = env['code.ngp'].search(
                    [('categ_id', '=', line.product_id.categ_id.id)],
                    limit=1
                )

                res = {
                    'ngp': line.product_id.code_ngp or '',
                    'classe': position.name if position else '',
                    'qty': line.product_qty or 0.0,
                    'uos': line.product_uom.name or '',
                    'price': line.price_subtotal or 0.0,
                }

                result.append(res)

            total += (line.product_qty or 0.0) * (line.price_unit or 0.0) * (1 - ((line.discount or 0.0) / 100.0))

        return result, total


class report_demandeachatngp(osv.AbstractModel):
    _name = 'report.demande_achat_ngp.report_demandeachatngp'
    _inherit = 'report.abstract_report'
    _template = 'demande_achat_ngp.report_demandeachatngp'
    _wrapped_report_class = demande_achat_ngp_parser