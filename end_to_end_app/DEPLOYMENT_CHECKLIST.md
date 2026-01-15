# Deployment Checklist

Use this checklist to ensure proper deployment of the sEMG Pipeline.

## Pre-Deployment

### Environment Setup
- [ ] Python 3.11+ installed
- [ ] Node.js 20+ installed
- [ ] Docker and Docker Compose installed (if using containers)
- [ ] Git repository cloned

### Configuration
- [ ] Copy `.env.example` to `.env`
- [ ] Configure TTS provider credentials (if using cloud providers)
- [ ] Set hardware device port (or leave empty for simulation)
- [ ] Update CORS origins for your domain
- [ ] Set appropriate log level (INFO for production)

### Dependencies
- [ ] Backend: `pip install -r requirements.txt`
- [ ] Frontend: `npm install`
- [ ] All Python packages installed successfully
- [ ] No npm dependency warnings

### Testing
- [ ] Run integration tests: `pytest tests/ -v`
- [ ] All tests passing
- [ ] Test API health endpoint: `curl http://localhost:8000/health`
- [ ] Test TTS providers: `curl http://localhost:8000/api/tts/providers`

## Development Deployment

### Backend
- [ ] Start backend: `uvicorn app:app --reload`
- [ ] Verify server starts on port 8000
- [ ] Check logs for errors
- [ ] Access API docs at http://localhost:8000/docs

### Frontend
- [ ] Create `.env.local` with API URL
- [ ] Start frontend: `npm run dev`
- [ ] Verify server starts on port 3000
- [ ] Check browser console for errors

### Smoke Testing
- [ ] Open http://localhost:3000
- [ ] Click "Initialize Hardware" - should succeed
- [ ] Click "Start Recording" - should show signal visualization
- [ ] Click "Stop Recording" - should stop cleanly
- [ ] Open calibration wizard - should load
- [ ] Test TTS in API docs

## Docker Deployment

### Build & Run
- [ ] `docker-compose build` completes successfully
- [ ] `docker-compose up -d` starts containers
- [ ] Check container status: `docker-compose ps`
- [ ] Both containers running and healthy

### Container Health
- [ ] Backend container responding
- [ ] Frontend container responding
- [ ] Check logs: `docker-compose logs -f`
- [ ] No critical errors in logs

### Network & Ports
- [ ] Port 8000 accessible (backend)
- [ ] Port 3000 accessible (frontend)
- [ ] WebSocket connections working
- [ ] CORS configured correctly

## Production Deployment

### Security
- [ ] Change default credentials
- [ ] Enable HTTPS/TLS
- [ ] Configure firewall rules
- [ ] Set secure CORS origins
- [ ] Implement authentication (API keys or JWT)
- [ ] Add rate limiting
- [ ] Review and restrict file permissions

### Performance
- [ ] Set `DEBUG=false`
- [ ] Configure multiple workers (Gunicorn)
- [ ] Enable production optimizations
- [ ] Set up CDN for frontend assets
- [ ] Configure caching where appropriate

### Monitoring
- [ ] Set up logging aggregation
- [ ] Configure log rotation
- [ ] Set up performance monitoring
- [ ] Configure alerting
- [ ] Set up uptime monitoring

### Backup & Recovery
- [ ] Configure automatic backups
- [ ] Test backup restoration
- [ ] Document recovery procedures
- [ ] Set up data retention policies

### Infrastructure
- [ ] Configure reverse proxy (Nginx)
- [ ] Set up SSL certificates
- [ ] Configure load balancer (if needed)
- [ ] Set up database (if using PostgreSQL)
- [ ] Configure persistent storage volumes

### Environment Variables
- [ ] All required variables set
- [ ] No sensitive data in version control
- [ ] Use secrets management service
- [ ] Document all environment variables

## Post-Deployment

### Verification
- [ ] Health check passing: `/health`
- [ ] API documentation accessible: `/docs`
- [ ] Frontend loads correctly
- [ ] Can create new user
- [ ] Can start/stop recording
- [ ] WebSocket connection works
- [ ] TTS synthesis works
- [ ] Calibration workflow works

### Performance Testing
- [ ] Run benchmark: `python scripts/benchmark_latency.py`
- [ ] Latency within acceptable range (<200ms)
- [ ] No memory leaks
- [ ] CPU usage normal
- [ ] Load testing completed

### Documentation
- [ ] Update deployment documentation
- [ ] Document any custom configurations
- [ ] Update runbooks
- [ ] Train operations team

### Monitoring Setup
- [ ] Logs flowing to aggregation service
- [ ] Metrics being collected
- [ ] Alerts configured and tested
- [ ] Dashboard created

## Rollback Plan

In case of issues:

1. **Docker Deployment**
   ```bash
   docker-compose down
   git checkout previous-version
   docker-compose up -d
   ```

2. **Manual Deployment**
   ```bash
   # Stop services
   pkill -f uvicorn
   pkill -f "npm run"
   
   # Restore previous version
   git checkout previous-version
   
   # Restart services
   # (follow deployment steps)
   ```

3. **Database Rollback** (if applicable)
   ```bash
   # Restore from backup
   psql < backup.sql
   ```

## Production Checklist Summary

### Critical Items
- [ ] All tests passing
- [ ] Security measures implemented
- [ ] HTTPS/TLS enabled
- [ ] Monitoring and alerting active
- [ ] Backups configured
- [ ] Documentation complete

### Performance Items
- [ ] Latency targets met
- [ ] Load testing completed
- [ ] Resource usage acceptable
- [ ] Scaling strategy defined

### Operational Items
- [ ] Team trained
- [ ] Runbooks created
- [ ] Support channels established
- [ ] Incident response plan ready

## Environment-Specific Notes

### Development
- Debug mode enabled
- Verbose logging
- Hot reload enabled
- Simulation mode OK

### Staging
- Production-like configuration
- Testing with real data
- Performance profiling
- Integration testing

### Production
- Debug mode disabled
- INFO level logging
- Multiple workers
- Real hardware (if applicable)
- Full monitoring
- Backup enabled

## Troubleshooting

### Common Issues

**Backend won't start:**
- Check Python version
- Verify all dependencies installed
- Check port 8000 not in use
- Review logs for errors

**Frontend won't start:**
- Check Node.js version
- Verify npm install completed
- Check port 3000 not in use
- Verify API URL configured

**Containers won't start:**
- Check Docker daemon running
- Verify docker-compose.yml syntax
- Check for port conflicts
- Review container logs

**WebSocket connection fails:**
- Check CORS configuration
- Verify WebSocket support enabled
- Check firewall rules
- Test with WSS in production

**TTS not working:**
- Check provider credentials
- Verify API keys valid
- Test provider availability
- Check fallback providers

## Sign-Off

Deployment completed by: _________________

Date: _________________

Environment: [ ] Development [ ] Staging [ ] Production

Verification completed: [ ] Yes [ ] No

Issues noted: _________________________________

Next review date: _________________

---

**Remember:** Always test in staging before production deployment!
