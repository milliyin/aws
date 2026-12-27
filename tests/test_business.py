import datetime,threading,unittest
from decimal import Decimal,ROUND_HALF_UP

def bill(start,end,rate):
 nights=(end-start).days;weekends=sum((start+datetime.timedelta(days=x)).weekday()>=5 for x in range(nights));base=rate*nights;surcharge=rate*Decimal("0.20")*weekends;subtotal=base+surcharge;discount=subtotal*Decimal("0.10") if nights>=7 else Decimal(0);return (subtotal-discount).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
class Store:
 def __init__(self):self.lock=threading.Lock();self.nights=set();self.stock=2
 def book(self,room,start,end):
  requested={(room,start+datetime.timedelta(days=x)) for x in range((end-start).days)}
  with self.lock:
   if requested&self.nights:return False
   self.nights|=requested;return True
 def order(self,q):
  with self.lock:
   if q<=0 or self.stock<q:return False
   self.stock-=q;return True
class BusinessTests(unittest.TestCase):
 def test_checkout_exclusive_and_overlap(self):
  s=Store();a=datetime.date(2026,1,1);b=datetime.date(2026,1,3);self.assertTrue(s.book("101",a,b));self.assertTrue(s.book("101",b,b+datetime.timedelta(1)));self.assertFalse(s.book("101",a,b))
 def test_booking_concurrency(self):
  s=Store();out=[];a=datetime.date(2026,1,1);ts=[threading.Thread(target=lambda:out.append(s.book("101",a,a+datetime.timedelta(2)))) for _ in range(8)];[t.start() for t in ts];[t.join() for t in ts];self.assertEqual(out.count(True),1)
 def test_billing_boundary_weekend(self):
  self.assertEqual(bill(datetime.date(2026,1,5),datetime.date(2026,1,12),Decimal(100)),Decimal("666.00"));self.assertEqual(bill(datetime.date(2026,1,5),datetime.date(2026,1,11),Decimal(100)),Decimal("620.00"))
 def test_inventory_contention(self):
  s=Store();out=[];ts=[threading.Thread(target=lambda:out.append(s.order(1))) for _ in range(10)];[t.start() for t in ts];[t.join() for t in ts];self.assertEqual(out.count(True),2);self.assertEqual(s.stock,0)
if __name__=="__main__":unittest.main()
