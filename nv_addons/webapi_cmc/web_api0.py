import json
from openerp import http
from openerp.http import request, Response
from datetime import date, timedelta
from collections import OrderedDict
import operator

import logging
_logger = logging.getLogger(__name__)

class OdooRequest(http.Controller):
    
    @http.route('/api/prod_image', auth='public', methods=['GET'])
    def get_list_event(self,**kwargs):
        data = []        
        
        #_logger.info ("ARGs",)
        headers_json = {'Content-Type': 'application/json'} 
        #_logger.info ("ARG: %s",**kw)
        #_logger.info ("ARG: %s",kwargs.get( 'ref' ))
        product = request.env['product.product'].sudo().search([('default_code', '=', kwargs.get( 'ref' ))])
        #_logger.info ("product: %s",product.id)
        #_logger.info ("product: %s",product.image)
        #_logger.info ("product: %s",product.image_attachment_id)
        prods=[]
        res={}
        if kwargs.get( 'ref' ):
            product = request.env['product.product'].sudo().search([('default_code', '=', kwargs.get( 'ref' ))], limit=1)
            if product:
                d = {
                        'reference': product.default_code, 
                        'image': product.image,
                    }
                key_order = ('reference', 'image')
                res = OrderedDict([(k, d[k]) for k in key_order])
                prods.append(res)
                 
     
        result = {
            'data': prods,
        }
        return Response(json.dumps(res, indent=3, sort_keys=False), headers=headers_json)
    
    '''@http.route('/api/list_prod_weight', auth='public', methods=['GET'])
    def get_list_prod(self):
        data = []
        
        machines = request.env['machinery'].sudo().search([('model_type', 'in', [1,3,4]),('status','=','active')], order='name')
        
        
        headers_json = {'Content-Type': 'application/json'} 
        for machine in machines:
            operations = request.env['mrp.production.operation'].sudo().search([('machine', '=', machine.id),('date','>=', date(date.today().year, 1, 1).isoformat()), ('state', 'in', ['confirmed','done'])], order='id')
            produced_qty=0
            unit=''
            prods=[]
            for op in operations:
                produced_qty+=op.weight
                unit=op.prod_id.product_uom_bis.name
                
            d = {
                   
                    'qte': round(produced_qty,2), 
                    'unite': unit,                       
                     
                }
            
            key_order = ('qte', 'unite')
            res = OrderedDict([(k, d[k]) for k in key_order])
            prods.append(res)
                                               
            data.append({
                    
                    'productions':prods,
                    'machine': machine.name,
                })   
     
        result = {
            'data': data,
        }
        return Response(json.dumps(result, indent=3, sort_keys=False), headers=headers_json)'''