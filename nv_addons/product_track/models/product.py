import time
from openerp.osv import osv, fields, expression
import openerp.addons.decimal_precision as dp
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)



class product_template(osv.osv):
    _inherit = "product.template"
      
    _columns = {
        'default_code': fields.related('product_variant_ids', 'default_code', type='char', string='Internal Reference', track_visibility='onchange'),
        'categ_id': fields.many2one('product.category','Internal Category', required=True, change_default=True, domain="[('type','=','normal')]" ,help="Select category for the current product", track_visibility='onchange'),
        'name': fields.char('Name', required=True, translate=True, select=True, track_visibility='onchange')

       
    }
    
    