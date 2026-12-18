from openerp import models


class sale_order_line(models.Model):
    _inherit = 'sale.order.line'
    _order = 'id asc'

    