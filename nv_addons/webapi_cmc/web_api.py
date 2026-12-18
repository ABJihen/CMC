# -*- coding: utf-8 -*-
'''import sys                       
reload(sys)                                                       
sys.setdefaultencoding('utf-8')  '''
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
        
        headers_json = {'Content-Type': 'application/json'} 
        prods=[]
        res={}
        if kwargs.get( 'ref' ):
            product = request.env['product.template'].sudo().search([('default_code', '=', kwargs.get( 'ref' ))], limit=1)
            if product:
                d = {
                        'reference': product.default_code, 
                        'image': product.image,
                    }
                key_order = ('reference', 'image')
                res = OrderedDict([(k, d[k]) for k in key_order])
                #_logger.info ("res: %s",res)
                prods.append(res)
                 
     
        result = {
            'data': prods,
        }
        return Response(json.dumps(res, indent=3, sort_keys=False), headers=headers_json)
    
    
    @http.route('/api/prod_create_after', auth='public', methods=['GET'])
    def get_list_prod(self,**kwargs):
        data = []        
        
        headers_json = {'Content-Type': 'application/json'} 
        prods=[]
        res={}
        if kwargs.get( 'date' ):
            products = request.env['product.template'].sudo().search([('create_date', '>=', kwargs.get('date')),('active','=',True)])
            if products:
                for product in products:
                    d = {
                            'Reference':    product.default_code, 
                            'Nom':          product.web_description,
                            'Classe':       product.classe.name,
                            'Categorie':    product.categ_id.name,
                            'Hierarchi':    product.categ_id.display_name,
                            'Marque':       product.product_brand_id.name,
                            'Image':        product.image,
                            'Vendu':        product.most_sold,
                            'Prix':        product.web_price,
                        }
                    key_order = ('Reference', 'Nom','Classe','Categorie','Hierarchi','Marque','Image','Vendu','Prix')
                    res = OrderedDict([(k, d[k]) for k in key_order])
                    #_logger.info ("res: %s",res)
                    prods.append(res)
        if kwargs.get( 'categorie' ): 
            categorie = request.env['product.category'].sudo().search([('name', '=', kwargs.get('categorie'))]) 
            #_logger.info ("categorie: %s",categorie)  
            if categorie:
                categ=categorie.id
                products = request.env['product.template'].sudo().search([('categ_id', '=', categ),('active','=',True)])
                if products:
                    for product in products:
                        d = {
                                'Reference':    product.default_code, 
                                'Nom':          product.web_description,
                                'Classe':       product.classe.name,
                                'Categorie':    product.categ_id.name,
                                'Hierarchi':    product.categ_id.display_name,
                                'Marque':       product.product_brand_id.name,
                                'Image':        product.image,
                                'Vendu':        product.most_sold,
                                'Prix':        product.web_price,
                            }
                        key_order = ('Reference', 'Nom','Classe','Categorie','Hierarchi','Marque','Image','Vendu','Prix')
                        res = OrderedDict([(k, d[k]) for k in key_order])
                        #_logger.info ("res: %s",res)
                        prods.append(res)     
     
        
        return Response(json.dumps(prods, indent=3, sort_keys=False, ensure_ascii=False), headers=headers_json)
    
    
    
    @http.route('/api/prod_price', auth='public', methods=['GET'])
    def get_list_price(self,**kwargs):
        data = []        
        
        headers_json = {'Content-Type': 'application/json'} 
        prods=[]
        res={}
        if kwargs.get( 'ref' ):
            product = request.env['product.template'].sudo().search([('default_code', '=', kwargs.get( 'ref' ))], limit=1)
            if product:
                d = {
                        'Reference': product.default_code, 
                        'Prix': product.web_price,
                    }
                key_order = ('Reference', 'Prix')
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