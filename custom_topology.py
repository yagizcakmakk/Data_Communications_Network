from mininet.topo import Topo

class MyTopo(Topo):
    def build(self):

        # Switchler
        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        s3 = self.addSwitch('s3')

        # Hostlar
        h1 = self.addHost('h1', ip='10.1.0.1/24')
        h2 = self.addHost('h2', ip='10.1.0.2/24')

        h3 = self.addHost('h3', ip='10.2.0.3/24')
        h4 = self.addHost('h4', ip='10.2.0.4/24')

        h5 = self.addHost('h5', ip='10.3.0.5/24')
        h6 = self.addHost('h6', ip='10.3.0.6/24')

        # Host bağlantıları
        self.addLink(h1, s1)
        self.addLink(h2, s1)

        self.addLink(h3, s2)
        self.addLink(h4, s2)

        self.addLink(h5, s3)
        self.addLink(h6, s3)

        # Switch bağlantıları (üçgen)
        self.addLink(s1, s2)
        self.addLink(s2, s3)
        self.addLink(s1, s3)

topos = {'mytopo': (lambda: MyTopo())}