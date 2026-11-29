 
 

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <netinet/ip.h>
#include <netinet/ip_icmp.h>

#define TOTAL_PACKETS 20
#define ROLL_NO "324106410070"
#define ASSIGNED_PROTOCOL "ICMP"

int main() {
    int sockfd;
    int packet_count = 0;
    unsigned char buffer[65536];

     
    sockfd = socket(AF_INET, SOCK_RAW, IPPROTO_ICMP);
    if (sockfd < 0) {
        perror("Socket creation failed (did you run with sudo?)");
        exit(1);
    }

    printf("ROLL_NO=%s\n", ROLL_NO);
    printf("ASSIGNED_PROTOCOL=%s\n", ASSIGNED_PROTOCOL);
    printf("\nListening for ICMP packets... (need %d packets)\n\n", TOTAL_PACKETS);

    while (packet_count < TOTAL_PACKETS) {
        struct sockaddr_in source_addr;
        socklen_t addr_len = sizeof(source_addr);

         int data_size = recvfrom(sockfd, buffer, sizeof(buffer), 0,
                                  (struct sockaddr *)&source_addr, &addr_len);
        if (data_size < 0) {
            perror("recvfrom failed");
            continue;
        }

         struct iphdr *ip_header = (struct iphdr *)buffer;

         unsigned int ip_header_len = ip_header->ihl * 4;

         if (ip_header->protocol != IPPROTO_ICMP) {
            continue;
        }

        /* ICMP header begins right after the IP header */
        struct icmphdr *icmp_header = (struct icmphdr *)(buffer + ip_header_len);

        packet_count++;

        struct in_addr src, dst;
        src.s_addr = ip_header->saddr;
        dst.s_addr = ip_header->daddr;

        printf("PACKET_NO=%d\n", packet_count);
        printf("SRC_IP=%s\n", inet_ntoa(src));
        printf("DST_IP=%s\n", inet_ntoa(dst));
        printf("PROTOCOL=ICMP\n");
        printf("PROTOCOL_NO=%d\n", ip_header->protocol);
        printf("TTL=%d\n", ip_header->ttl);
        printf("PACKET_SIZE=%d\n", data_size);
        printf("ICMP_TYPE=%d\n", icmp_header->type);
        printf("ICMP_CODE=%d\n", icmp_header->code);

         
        printf("IP_IDENTIFICATION=%d\n", ntohs(ip_header->id));

        printf("\n");
        fflush(stdout);
    }

    printf("Capture complete. Total ICMP packets captured: %d\n", packet_count);

    close(sockfd);
    return 0;
}