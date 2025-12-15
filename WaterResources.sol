pragma solidity >= 0.8.11 <= 0.8.11;
pragma experimental ABIEncoderV2;
//WaterResources solidity code
contract WaterResources {

    uint public resourceCount = 0; 
    mapping(uint => resource) public resourceList; 
     struct resource
     {
       string resource_id;
       string area_name;
       string allocated_water;
       string allocation_type;
       string allocated_date;
       string water_quality;
     }
 
   // events 
   event resourceCreated(uint indexed _resourceId);
   
   //function  to save resource details to Blockchain
   function saveResource(string memory rid, string memory aname, string memory aw, string memory at, string memory ad,string memory quality) public {
      resourceList[resourceCount] = resource(rid, aname, aw, at, ad, quality);
      emit resourceCreated(resourceCount);
      resourceCount++;
    }

     //get Resource count
    function getResourceCount()  public view returns (uint) {
          return  resourceCount;
    }

    uint public billCount = 0; 
    mapping(uint => bill) public billList; 
     struct bill
     {
       string bill_no;
       string customer_id;
       string customer_name;
       string consume_water;
       string bill_amount;
       string bill_date;
       string payment;
     }

     function updatePayment(uint i, string memory value) public { 
      billList[i].payment = value;
   }
 
   // events 
   event billCreated(uint indexed _billId);
   
   //function  to save Bill details to Blockchain
   function saveBill(string memory bno, string memory cid, string memory cname, string memory cwater, string memory ba, string memory bd, string memory pay ) public {
      billList[billCount] = bill(bno, cid, cname, cwater, ba, bd, pay);
      emit billCreated(billCount);
      billCount++;
    }

    //get Bill count
    function getBillCount()  public view returns (uint) {
          return billCount;
    }

     function getResourceid(uint i) public view returns (string memory) {
        resource memory doc = resourceList[i];
	return doc.resource_id;
    }

    function getAreaname(uint i) public view returns (string memory) {
        resource memory doc = resourceList[i];
	return doc.area_name;
    }

    function getAllocatedwater(uint i) public view returns (string memory) {
        resource memory doc = resourceList[i];
	return doc.allocated_water;
    }    

    function getAllocationtype(uint i) public view returns (string memory) {
        resource memory doc = resourceList[i];
	return doc.allocation_type;
    }

    function getAllocateddate(uint i) public view returns (string memory) {
        resource memory doc = resourceList[i];
	return doc.allocated_date;
    }

    function getWaterquality(uint i) public view returns (string memory) {
        resource memory doc = resourceList[i];
	return doc.water_quality;
    }
    
    function getBillno(uint i) public view returns (string memory) {
        bill memory doc = billList[i];
	return doc.bill_no;
    }

    function getCustomerid(uint i) public view returns (string memory) {
        bill memory doc = billList[i];
	return doc.customer_id;
    }    

    function getCustomername(uint i) public view returns (string memory) {
        bill memory doc = billList[i];
	return doc.customer_name;
    } 

    function getConsumewater(uint i) public view returns (string memory) {
        bill memory doc = billList[i];
	return doc.consume_water;
    } 

    function getBillamount(uint i) public view returns (string memory) {
        bill memory doc = billList[i];
	return doc.bill_amount;
    } 

    function getBilldate(uint i) public view returns (string memory) {
        bill memory doc = billList[i];
	return doc.bill_date;
    } 

    function getPayment(uint i) public view returns (string memory) {
        bill memory doc = billList[i];
	return doc.payment;
    } 

}