ps_multi = zeros(7, 73, 1970);
filename = {
    'stft_428_notds.mat'
    'stft_439_notds.mat'
    'stft_461_notds.mat'
    'stft_462ex_notds.mat'
    'stft_TJ049sz1.mat'
    'stft_TJ049sz2.mat'
    'stftwork_487038.mat'
    'stftwork_487044.mat'
    'stftwork_489000.mat'
    'stftwork_498030.mat'
 };
load('./stft_462sz11.mat')
for cc = 1:length(stft_plus)
            ps = cell2mat(stft_plus(cc).stft(1,4));
            ps = (ps - mean(ps,2))./std(ps,0,2);
            if cc== 1

              ps_avg = ps;
             else
              ps_avg = ps_avg +ps;
             end
     
end 
h = length(ps(:,1));
w = length(ps(1,:));
disp(ps(10,100))

ps_avg = [zeros(h, 1970-length(ps(1,:))) ps_avg];
ps_multi(1,:,:) = ps_avg/cc;

for ff = 1:length(filename)
    load(filename{ff});
    if ff == 1
         for cc = 1:length(stft_plus)
            ps = cell2mat(stft_plus(cc).stft(1,4));

            ps = (ps - mean(ps,2))./std(ps,0,2);
            if cc== 1

              ps_avg = ps;
             else
              ps_avg = ps_avg +ps;
             end
          %figure
          %image(cell2mat(stft_plus(cc).stft(1,4)));
            %set(gca,'ydir','normal');
        end
        ps_avg = ps_avg/length(stft_plus);
        ps_multi(2, :,:) = ps_avg;
        
    else
        for cc = 1:length(stft_plus)
         ps = cell2mat(stft_plus(cc).stft(1,4));
         disp(ps(10,100))
         ps = (ps - mean(ps,2))./std(ps,0,2);
            if cc== 1

              ps_avg = ps;
             else
              ps_avg = ps_avg +ps;
             end
          %figure
          %image(cell2mat(stft_plus(cc).stft(1,4)));
            %set(gca,'ydir','normal');
        end
        ps_avg = ps_avg/length(stft_plus);

        ps_multi(ff+1,:,:) = ps_avg;
    end
    
end
v = [squeeze(var(ps_multi(:,:,1:end-w-1))) squeeze(var(ps_multi(:,:,end-w:end)))];
A = figure;



image(v(1:44,1051:1900)*200)
title('Variance of Normalized Power Across Patients')
set(gca,'ydir','normal');
set(gca, 'XTick', [0:100:800])
set(gca, 'XTickLabel', [-75:10:5])
set(gca, 'YTick', [4:10:44])
set(gca, 'YTickLabel', [12:10:52])
ylabel('Frequency (Hz)')
xlabel('Time (s)')
colorbar('TickLabels', [10:10:60]/100)
hold on
x = zeros(1,45);
x(:,:) = 1800;
plot(x, [0:44], 'r')
saveas(A, 'AVGVariance', 'epsc')