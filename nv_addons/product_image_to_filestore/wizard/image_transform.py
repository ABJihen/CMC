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
import time
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _
from openerp.exceptions import Warning
from datetime import date
from dateutil.relativedelta import relativedelta
from datetime import datetime
import json
import logging
_logger = logging.getLogger(__name__)

class image_transform_wizard(models.TransientModel):
    _name = 'image.transform.wizard'
    _description = "Image Transform Wizard"


    
    class_id = fields.Many2one('product.category', 'Class' )
    categ_id= fields.Many2one('product.category', 'Category')
    
  


    @api.multi
    def transform(self):

        domain = []
        search=[('active', '=', True),('image', '!=', False),('image_attachment_id','=',False)]
        if self.class_id:
            #domain.append(('weight_net', '=', float(self.weight)))
            search.append(('classe','=',self.class_id.id))
        if self.categ_id:
            #domain.append(('weight_net', '=', float(self.weight)))
            search.append(('categ_id','=',self.categ_id.id))
        products=self.env['product.template'].search(search, limit=500)
        
        _logger.info("domain search %s",search)
        _logger.info("domain products %s",products)
        _logger.info("domain len %s",len(products))
        for product in products:
            _logger.info("product id %s", product.image)
            if product.image:
                _logger.info("product id %s", product.id)
                image_id = product.image_attachment_id.id
                image_small_id = product.image_small_attachment_id.id
                image_medium_id = product.image_medium_attachment_id.id
                for variant in product.product_variant_ids:
                    image_variant_id = variant.image_variant_attachment_id.id
                    if not image_variant_id:
                        image_variant_id = self.pool['ir.attachment'].create(self._cr, self._uid, {'name': 'Product Variant Image'}, context=None)
                        variant.write({'image_variant_attachment_id': image_variant_id})
                    image = tools.image_resize_image_big(product.image)         
                    #product = self.browse(self._cr, self._uid, id, context=None)           
                    self.pool['ir.attachment'].write(self._cr, self._uid, image_variant_id, {'datas': image}, context=None)            
                if not (image_id and image_small_id and image_medium_id):
                    image_id = self.pool['ir.attachment'].create(self._cr, self._uid,{'name': 'Product Image'}, context=None)
                    image_small_id = self.pool['ir.attachment'].create(self._cr, self._uid,{'name': 'Product Small Image'}, context=None)
                    image_medium_id = self.pool['ir.attachment'].create(self._cr, self._uid, {'name': 'Product Medium Image'}, context=None)
                    product.write({'image_attachment_id': image_id,
                                             'image_small_attachment_id': image_small_id,
                                             'image_medium_attachment_id':image_medium_id}
                                    )
                    
                _logger.info("product attach %s", image_id)
                images = tools.image_get_resized_images(product.image, return_big=True, avoid_resize_medium=True)
                self.pool['ir.attachment'].write(self._cr, self._uid, image_id, {'datas': images['image']}, context=None)
                self.pool['ir.attachment'].write(self._cr, self._uid, image_small_id, {'datas': images['image_small']}, context=None)
                self.pool['ir.attachment'].write(self._cr, self._uid,image_medium_id, {'datas': images['image_medium']}, context=None)

        return {
            'name': _('Articles'),
            'view_type': 'form',
            "view_mode": 'kanban,tree,form',
            'res_model': 'product.template',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'view_id': False,
            'search_view_id': False
        }
        
        
    